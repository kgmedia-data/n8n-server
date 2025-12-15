import os, json, time, base64
import requests
from google.cloud import storage
from google.oauth2 import service_account
from fake_useragent import UserAgent
from google.cloud import storage
import argparse
from datetime import datetime, timedelta

class EPaperCrawler():
    def __init__(self, running_date, publisher):
        super(EPaperCrawler, self).__init__()
        self.running_date = running_date
        self.publisher = publisher
        self.project = os.getenv("GOOGLE_STORAGE_PROJECT_ID")
        self.bucket_name = os.getenv("GOOGLE_STORAGE_BUCKET_ID")

        gcp_sa_key = json.loads(base64.b64decode(os.getenv("GCP_SA_KEY")).decode('utf-8'))
        gcs_cred = service_account.Credentials.from_service_account_info(gcp_sa_key)
        storage_client = storage.Client(credentials=gcs_cred, project=self.project)
        self.bucket = storage_client.get_bucket(self.bucket_name)

    def run(self):
        proxies = {"https": os.getenv("EPAPER_SOCKS5_PROXY")}
        headers = {"User-Agent": UserAgent().random}
        destination_path = "printed_paper/"
        if self.publisher == "media-indonesia":  # Media-Indonesia
            url = "https://micms.mediaindonesia.com/api/epaper/get/" + self.running_date
            print(f"Getting Epaper url from: {url}")
            response = requests.get(url, headers=headers, proxies=proxies)
            
            pdf_url = None
            if response.status_code == 200:
                pdf_url = response.json()['data']['url']
                print(f"Get PDF url: {pdf_url}")

            # Get all pages url using browserless chrome
            pageurl_json = []
            if pdf_url:
                browserless_url = "https://chrome.browserless.io/function"
                browserless_token = os.getenv("BROWSERLESS_TOKEN")
                js_body = f"""
                    // Ganti 'module.exports =' jadi 'export default'
                    export default async ({{ page }}) => {{

                    const url = '{pdf_url}';

                    if (!url || url.includes('$json')) return {{ error: "URL tidak valid" }};

                    await page.goto(url, {{ waitUntil: 'networkidle0' }});

                    try {{
                        await page.waitForFunction(() => {{
                            return window.fliphtml5_pages && window.fliphtml5_pages.length > 0;
                        }}, {{ timeout: 15000 }});
                    }} catch (e) {{
                        return {{ error: "Timeout: Data halaman tidak ditemukan dalam 15 detik." }};
                    }}

                    const data = await page.evaluate(() => {{
                        const pages = window.fliphtml5_pages || [];
                        return pages.map((p, index) => {{
                            let rawPath = p.n || p.t || "";
                            if (rawPath.startsWith('./')) rawPath = rawPath.substring(2);
                            if (rawPath.startsWith('/')) rawPath = rawPath.substring(1);
                            const baseUrl = window.location.href.replace(/\\/$/, '') + '/';
                            return {{
                                halaman: index + 1,
                                image_url: rawPath.startsWith('http') ? rawPath : baseUrl + rawPath,
                                raw_path: rawPath
                            }};
                        }});
                    }});

                    return data;
                    }};
                """

                browserless_headers = {"Content-Type": "application/javascript"}
                params = {
                    "token": browserless_token
                }
                response = requests.post(browserless_url, headers=browserless_headers, params=params, data=js_body)
                pageurl_json = response.json()
            else:
                print(f"PDF url not found, status code: {response.status_code}")

            # get page url list
            page_url_list = []
            if pageurl_json:
                try:
                    for p in pageurl_json:
                        pageurl = p['image_url'].replace('/#p=1', '')
                        page_url_list.append(pageurl)
                except Exception as e:
                    print("Failed get pageurl with error:", e)
            else:
                print("Page urls not found")
            
            print("---------------------------------------------------------------------------------------------------------------------------")
            pages_track = 0
            a = 0
            for i in range(0, len(page_url_list)):
                pages_track = pages_track + 1
                img_url = page_url_list[i]
                print(f"Getting image: {img_url}")
                response = requests.get(img_url)
                if response.status_code == 200:
                    image_content = response.content
                    if len(page_url_list) <= 16:
                        if pages_track <= 12:
                            pages = str(pages_track).zfill(2)
                        else:
                            a += 1
                            pages = f"A{a}"
                    else:
                        if pages_track <= 16:
                            pages = str(pages_track).zfill(2)
                        else:
                            a += 1
                            pages = f"A{a}"
                else:
                    print(f"[ERROR]: Failed to get image: {page_url_list[i]}, status code: {response.status_code}")
                    break

                file_name = f"publisher={self.publisher}/dt={self.running_date}/pages/{pages}.jpg"
                gcs_file_path = destination_path + file_name
                self.upload_to_gcs(gcs_file_path, image_content)
                time.sleep(1)
                
        return
    
    def upload_to_gcs(self, gcs_file_path: str, content: bytes, content_type="image/png"):
        blob = self.bucket.blob(gcs_file_path)
        blob.upload_from_string(content, content_type=content_type)
        print(f"{gcs_file_path} uploaded to GCS bucket {self.bucket_name}.")


if __name__ == "__main__":
    # today = (datetime.utcnow() + timedelta(hours=7)).date()
    today = datetime.now()
    yesterday = today - timedelta(days = 1)

    parser = argparse.ArgumentParser()
    parser.add_argument("--publisher", help="publisher")
    parser.add_argument("--date", help="running date", default=yesterday.strftime('%Y-%m-%d'))
    args = parser.parse_args()
    
    # publisher = [p.strip() for p in args.publisher.split(",")]
    crawler = EPaperCrawler(running_date=args.date, publisher=args.publisher)
    crawler.run()