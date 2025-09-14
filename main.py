from flask import Flask
from flask import render_template, request, redirect
from bs4 import BeautifulSoup
import requests
from playwright.sync_api import sync_playwright
import time

app = Flask(__name__)

"""
Do this when scraping a website to avoid getting blocked.
headers = {
      'User-Agent':
      'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
      'Accept':
      'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
      'Accept-Language': 'en-US,en;q=0.5',
}
response = requests.get(URL, headers=headers)
"""

db = {
    "Berlinstartupjobs": {},
    "Weworkremotely": {},
    "Web3.career": {},
}

sites = {
    "Berlinstartupjobs": "https://berlinstartupjobs.com/skill-areas/",
    "Weworkremotely": "https://weworkremotely.com/remote-jobs/search",
    "Web3.career": "https://web3.career/",
}


# https://weworkremotely.com/remote-jobs/search?term=python
# https://berlinstartupjobs.com/skill-areas/python/
# https://web3.career/python-jobs


"""
scraper function
"""
def scrap_berlinstartupjobs(keyword):
    # https://berlinstartupjobs.com/skill-areas/python/

    # modal 있어서 playwright 사용,,,,
    p = sync_playwright().start()

    browser = p.chromium.launch(headless=False)

    page = browser.new_page()

    page.goto(f"{sites['Berlinstartupjobs']}{keyword}/")

    time.sleep(3)

    page.click("button.mc-closeModal")

    time.sleep(3)

    content = page.content()

    p.stop()

    soup = BeautifulSoup(content, "html.parser")
    jobs = soup.find_all("li", class_="bjs-jlid")

    for job in jobs:
        job_position_h4 = job.find("h4", class_="bjs-jlid__h")
        job_position = job_position_h4.text
        job_company = job.find("a", class_="bjs-jlid__b").text
        job_location = job_company
        job_link = job_position_h4.find("a")["href"]

        result = {
            "position": job_position,
            "company": job_company,
            "location": job_location,
            "link": job_link
        }
        if keyword not in db["Berlinstartupjobs"]:
            db["Berlinstartupjobs"][keyword] = []
        
        db["Berlinstartupjobs"][keyword].append(result)

def scrap_weworkremotely(keyword):
    # https://weworkremotely.com/remote-jobs/search?term=python
    # https://weworkremotely.com/remote-jobs/search?term=react

    # print(f"{sites['Weworkremotely']}?term={keyword}")

    # 이 사이트도 Just a moment... 라는 로딩 페이지가 있어서 playwright 사용,,,,
    p = sync_playwright().start()
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto(f"{sites['Weworkremotely']}?term={keyword}")
    time.sleep(3)
    content = page.content()

    p.stop()

    soup = BeautifulSoup(content, "html.parser")
    
    jobs = soup.find_all("li", class_="new-listing-container")
    
    for job in jobs:
        job_position = job.find("h3", class_="new-listing__header__title").text
        job_company = job.find("p", class_="new-listing__company-name").text
        job_location = job.find("p", class_="new-listing__company-headquarters").text
        job_link = job.find("a")["href"]
        
        result = {
            "position": job_position,
            "company": job_company,
            "location": job_location,
            "link": f"https://weworkremotely.com{job_link}"
        }
        if keyword not in db["Weworkremotely"]:
            db["Weworkremotely"][keyword] = []
        
        db["Weworkremotely"][keyword].append(result)


def scrap_web3career(keyword):
    # https://web3.career/python-jobs
    # https://web3.career/react-jobs
    response = requests.get(f"{sites['Web3.career']}{keyword}-jobs")

    soup = BeautifulSoup(response.text, "html.parser")
    jobs = soup.find_all("tr", class_="table_row")

    for job in jobs:
        job_position_div = job.find("div", class_="job-title-mobile")
        job_position = job_position_div.text
        job_company = job.find("td", class_="job-location-mobile").text
        job_location = job_company
        job_link = job_position_div.find("a")["href"]
        
        result = {
            "position": job_position,
            "company": job_company,
            "location": job_location,
            "link": f"{sites['Web3.career']}{job_link}"
        }

        if keyword not in db["Web3.career"]:
            db["Web3.career"][keyword] = []
        
        db["Web3.career"][keyword].append(result)


"""
scraper function
end
"""


@app.route("/search")
def search():
    keyword = request.args.get("keyword")
    if keyword == None:
        return redirect("/")

    site = request.args.get("site")
    if site not in sites:
        return redirect("/")

    if keyword in db[site]:
        jobs = db[site][keyword]
    else:
        # scrapper
        if site == "Berlinstartupjobs":
            scrap_berlinstartupjobs(keyword)
        elif site == "Weworkremotely":
            scrap_weworkremotely(keyword)
        elif site == "Web3.career":
            scrap_web3career(keyword)

        if keyword not in db[site]:
            jobs = []
        else:
            jobs = db[site][keyword]

    # print(jobs)

    return render_template("search.html", keyword=keyword, jobs=jobs, site=site, length=len(jobs))


@app.route("/")
def hello_world():
    return render_template("home.html")


if __name__ == "__main__":
    app.run()





