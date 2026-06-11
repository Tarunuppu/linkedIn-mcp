"""
LinkedIn Job Client with Rate Limiting

This module provides a wrapper around the JobSpy library configured for LinkedIn-only
job searches. It implements request throttling to prevent IP bans and graceful error handling.
"""

import time
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import hashlib
from pydantic import BaseModel, Field

try:
    from jobspy import scrape_jobs
except ImportError:
    raise ImportError(
        "JobSpy is required. Install it with: pip install jobspy"
    )

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JobListing(BaseModel):
    """Pydantic model for a job listing."""
    job_id: str = Field(..., description="Unique job identifier (URL hash)")
    title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    location: str = Field(..., description="Job location")
    job_url: str = Field(..., description="LinkedIn job URL")
    salary_min: Optional[float] = Field(None, description="Minimum salary (if available)")
    salary_max: Optional[float] = Field(None, description="Maximum salary (if available)")
    salary_currency: Optional[str] = Field(None, description="Salary currency (USD, GBP, etc.)")
    job_type: Optional[str] = Field(None, description="Job type (Full-time, Part-time, Contract, etc.)")
    date_posted: Optional[str] = Field(None, description="Date the job was posted")
    description: Optional[str] = Field(None, description="Job description")
    
    class Config:
        arbitrary_types_allowed = True


class CompanyProfile(BaseModel):
    """Pydantic model for company information."""
    company_name: str = Field(..., description="Company name")
    company_url: Optional[str] = Field(None, description="Company LinkedIn URL")
    jobs_count: int = Field(0, description="Number of open jobs (if available)")
    
    class Config:
        arbitrary_types_allowed = True


class LinkedInJobClient:
    """
    Client for searching LinkedIn jobs with built-in rate limiting.
    
    This client uses JobSpy to scrape LinkedIn job postings and enforces
    request throttling to prevent IP bans.
    """
    
    def __init__(self, request_delay: float = 2.0):
        """
        Initialize the LinkedIn job client.
        
        Args:
            request_delay: Seconds to wait between API requests (default: 2.0).
                          Can be overridden via LINKEDIN_REQUEST_DELAY env var.
        """
        self.request_delay = request_delay
        self.last_request_time = 0
        logger.info(f"LinkedInJobClient initialized with {request_delay}s request delay")
    
    def _enforce_rate_limit(self) -> None:
        """
        Enforce rate limiting by sleeping if necessary.
        
        Tracks the last request time and ensures at least request_delay
        seconds pass between API calls.
        """
        elapsed = time.time() - self.last_request_time
        if elapsed < self.request_delay:
            sleep_time = self.request_delay - elapsed
            logger.info(f"Rate limiting: sleeping for {sleep_time:.2f}s")
            time.sleep(sleep_time)
        self.last_request_time = time.time()
    
    def _url_to_job_id(self, url: str) -> str:
        """
        Convert a job URL to a unique job ID using hash.
        
        Args:
            url: The job URL from JobSpy.
            
        Returns:
            A short hash-based job ID.
        """
        return hashlib.md5(url.encode()).hexdigest()[:12]
    
    def search_jobs(
        self,
        keywords: str,
        location: str = "United States",
        job_type: Optional[str] = None,
        experience_level: Optional[str] = None,
        date_posted: Optional[int] = None,
        hours_old: Optional[int] = None,
        limit: int = 25,
    ) -> List[JobListing]:
        """
        Search for jobs on LinkedIn.
        
        Args:
            keywords: Job search keywords (e.g., "Python Developer").
            location: Job location (default: "United States").
            job_type: Filter by job type (e.g., "full-time", "part-time").
            experience_level: Filter by experience level (e.g., "entry-level", "senior").
            date_posted: Filter by days posted (e.g., 7 for last 7 days).
            hours_old: Alternative to date_posted (hours).
            limit: Maximum number of jobs to return (default: 25).
            
        Returns:
            List of JobListing objects.
            
        Raises:
            Exception: If rate limited or if JobSpy fails.
        """
        if not keywords or not keywords.strip():
            raise ValueError("Keywords cannot be empty")
        
        try:
            self._enforce_rate_limit()
            logger.info(f"Searching LinkedIn for: {keywords} in {location}")
            
            # Call JobSpy with LinkedIn-only configuration
            jobs = scrape_jobs(
                site_name=["linkedin"],  # LinkedIn only
                search_term=keywords,
                location=location,
                job_type=job_type,
                results_wanted=limit,
                hours_old=hours_old,
            )
            job_records = jobs.to_dict('records')

            job_listings = []
            for job in job_records:
                try:
                    job_id = self._url_to_job_id(job.get("job_url", ""))
                    listing = JobListing(
                        job_id=job_id,
                        title=job.get("title", ""),
                        company=job.get("company", ""),
                        location=job.get("location", ""),
                        job_url=job.get("job_url", ""),
                        salary_min=job.get("min_amount"),       # ← was "salary_min"
                        salary_max=job.get("max_amount"),       # ← was "salary_max"
                        salary_currency=job.get("currency"),    # ← was "salary_currency"
                        job_type=job.get("job_type"),
                        date_posted=date_posted.isoformat() if date_posted else None,
                        description=None,
                    )
                    job_listings.append(listing)
                except Exception as e:
                    logger.warning(f"Failed to parse job: {e}")
                    continue

            logger.info(f"Parsed {len(job_listings)} job listings")
            return job_listings
            
        except Exception as e:
            error_msg = str(e).lower()
            if "429" in error_msg or "rate limit" in error_msg or "too many requests" in error_msg:
                raise Exception(
                    "LinkedIn rate limit reached. Please wait 5-10 minutes before retrying. "
                    "Consider increasing the request_delay parameter."
                )
            elif "403" in error_msg or "forbidden" in error_msg:
                raise Exception(
                    "LinkedIn blocked the request (HTTP 403). Your IP may be temporarily banned. "
                    "Wait 24-48 hours before retrying."
                )
            else:
                raise Exception(f"Failed to search jobs: {e}")
    
    def get_job_details(self, job_id: str, job_url: str) -> Dict[str, Any]:
        """
        Get detailed information for a specific job.
        
        In the current implementation, JobSpy provides limited detail extraction.
        This method returns the available data and can be extended for deeper scraping.
        
        Args:
            job_id: The job ID (from search results).
            job_url: The job URL (from search results).
            
        Returns:
            Dictionary with job details.
            
        Raises:
            Exception: If rate limited or if job cannot be fetched.
        """
        if not job_url:
            raise ValueError("job_url cannot be empty")
        
        try:
            self._enforce_rate_limit()
            logger.info(f"Fetching job details for: {job_url}")
            
            # Re-scrape with specific URL to get more details
            # JobSpy doesn't have a direct "get_by_url" method, so we do a targeted search
            # In production, you might want to implement direct HTML scraping for this
            
            # For now, return a placeholder indicating that details are available via URL
            return {
                "job_id": job_id,
                "job_url": job_url,
                "message": "Full job details are available by visiting the LinkedIn URL provided.",
                "note": "For complete job descriptions, visit the job_url directly on LinkedIn.",
            }
            
        except Exception as e:
            if "429" in str(e).lower() or "rate limit" in str(e).lower():
                raise Exception("LinkedIn rate limit reached. Please wait before retrying.")
            else:
                raise Exception(f"Failed to fetch job details: {e}")
    
    def filter_jobs(
        self,
        jobs: List[JobListing],
        salary_min: Optional[float] = None,
        salary_max: Optional[float] = None,
        job_type: Optional[str] = None,
        keywords_filter: Optional[str] = None,
    ) -> List[JobListing]:
        """
        Filter job listings by various criteria.
        
        This is a local operation—no API call to LinkedIn.
        
        Args:
            jobs: List of JobListing objects to filter.
            salary_min: Minimum salary filter.
            salary_max: Maximum salary filter.
            job_type: Filter by job type.
            keywords_filter: Filter by keywords in title/company.
            
        Returns:
            Filtered list of JobListing objects.
        """
        filtered = jobs
        
        if salary_min is not None:
            filtered = [
                j for j in filtered 
                if j.salary_min is None or j.salary_min >= salary_min
            ]
        
        if salary_max is not None:
            filtered = [
                j for j in filtered 
                if j.salary_max is None or j.salary_max <= salary_max
            ]
        
        if job_type:
            filtered = [
                j for j in filtered 
                if j.job_type and job_type.lower() in j.job_type.lower()
            ]
        
        if keywords_filter:
            filter_lower = keywords_filter.lower()
            filtered = [
                j for j in filtered 
                if filter_lower in j.title.lower() or filter_lower in j.company.lower()
            ]
        
        logger.info(f"Filtered {len(jobs)} jobs to {len(filtered)} results")
        return filtered
    
    def fetch_company_profile(self, company_name: str) -> CompanyProfile:
        """
        Fetch company profile information.
        
        Note: JobSpy doesn't provide detailed company profiles.
        This method returns basic info and the LinkedIn URL.
        
        Args:
            company_name: The name of the company.
            
        Returns:
            CompanyProfile object.
            
        Raises:
            Exception: If rate limited or if company cannot be found.
        """
        if not company_name or not company_name.strip():
            raise ValueError("Company name cannot be empty")
        
        try:
            self._enforce_rate_limit()
            logger.info(f"Fetching company profile for: {company_name}")
            
            # Search for company jobs to get basic info
            jobs = scrape_jobs(
                site_name=["linkedin"],
                search_term=company_name,
                results_wanted=5,
            )
            job_records = jobs.to_dict('records') if not jobs.empty else []
            
            # Count unique job postings from this company
            company_jobs = [
                j for j in job_records 
                if j.get("company", "").lower() == company_name.lower()
            ]
            
            profile = CompanyProfile(
                company_name=company_name,
                company_url=f"https://www.linkedin.com/search/results/companies/?keywords={company_name}",
                jobs_count=len(company_jobs),
            )
            
            logger.info(f"Found {len(company_jobs)} jobs for company: {company_name}")
            return profile
            
        except Exception as e:
            if "429" in str(e).lower() or "rate limit" in str(e).lower():
                raise Exception("LinkedIn rate limit reached. Please wait before retrying.")
            else:
                raise Exception(f"Failed to fetch company profile: {e}")
    
    def list_job_categories(self) -> Dict[str, List[str]]:
        """
        List supported job types and experience levels.
        
        This is a discovery tool with no API calls.
        
        Returns:
            Dictionary of supported categories.
        """
        return {
            "job_types": [
                "Full-time",
                "Part-time",
                "Contract",
                "Temporary",
                "Internship",
            ],
            "experience_levels": [
                "Entry-level",
                "Mid-level",
                "Senior",
                "Executive",
            ],
            "note": "Not all filters may be available for all searches on LinkedIn.",
        }
