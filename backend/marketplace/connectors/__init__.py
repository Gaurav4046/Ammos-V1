"""
AMMOS v2 - Wave 6 Marketplace Connectors Package
Exports all 17 concrete marketplace connectors.
"""

from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.connectors.upwork import UpworkConnector
from backend.marketplace.connectors.freelancer import FreelancerConnector
from backend.marketplace.connectors.fiverr import FiverrConnector
from backend.marketplace.connectors.peopleperhour import PeoplePerHourConnector
from backend.marketplace.connectors.guru import GuruConnector
from backend.marketplace.connectors.wellfound import WellfoundConnector
from backend.marketplace.connectors.remoteok import RemoteOKConnector
from backend.marketplace.connectors.linkedin_jobs import LinkedInJobsConnector
from backend.marketplace.connectors.indeed import IndeedConnector
from backend.marketplace.connectors.google_jobs import GoogleJobsConnector
from backend.marketplace.connectors.google_search import GoogleSearchConnector
from backend.marketplace.connectors.rss_feed import RSSFeedConnector
from backend.marketplace.connectors.reddit import RedditConnector
from backend.marketplace.connectors.website_scraper import WebsiteScraperConnector
from backend.marketplace.connectors.manual_import import ManualImportConnector
from backend.marketplace.connectors.csv_import import CSVImportConnector
from backend.marketplace.connectors.future_api import FutureAPIConnector

ALL_CONNECTORS = [
    UpworkConnector,
    FreelancerConnector,
    FiverrConnector,
    PeoplePerHourConnector,
    GuruConnector,
    WellfoundConnector,
    RemoteOKConnector,
    LinkedInJobsConnector,
    IndeedConnector,
    GoogleJobsConnector,
    GoogleSearchConnector,
    RSSFeedConnector,
    RedditConnector,
    WebsiteScraperConnector,
    ManualImportConnector,
    CSVImportConnector,
    FutureAPIConnector
]
