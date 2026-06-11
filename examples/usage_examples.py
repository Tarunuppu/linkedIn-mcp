"""
Example usage of the LinkedIn Job Search MCP Server

This file demonstrates how to use the server programmatically.
In practice, you'll use this via Claude/ChatGPT through MCP integration.
"""

import asyncio
from src.linkedin_client import LinkedInJobClient


async def example_search_jobs():
    """Example: Search for jobs on LinkedIn"""
    client = LinkedInJobClient(request_delay=2.0)
    
    try:
        print("🔍 Searching for Python Developer jobs in San Francisco...")
        jobs = client.search_jobs(
            keywords="Python Developer",
            location="San Francisco, CA",
            job_type="full-time",
            limit=5
        )
        
        print(f"\n✅ Found {len(jobs)} jobs:\n")
        for job in jobs:
            print(f"  • {job.title} at {job.company}")
            print(f"    Location: {job.location}")
            print(f"    Job ID: {job.job_id}")
            print(f"    URL: {job.job_url}\n")
            
    except Exception as e:
        print(f"❌ Error: {e}")


async def example_filter_jobs():
    """Example: Filter jobs by criteria"""
    client = LinkedInJobClient(request_delay=2.0)
    
    try:
        print("🔍 Searching for Data Scientist jobs...")
        jobs = client.search_jobs(
            keywords="Data Scientist",
            location="Remote",
            limit=10
        )
        
        print(f"\n📊 Filtering by salary ($100k - $200k)...")
        filtered = client.filter_jobs(
            jobs=jobs,
            salary_min=100000,
            salary_max=200000
        )
        
        print(f"✅ Found {len(filtered)} jobs matching salary range:\n")
        for job in filtered:
            salary_str = ""
            if job.salary_min or job.salary_max:
                salary_str = f" (${job.salary_min or 'N/A'} - ${job.salary_max or 'N/A'})"
            print(f"  • {job.title} at {job.company}{salary_str}")
            
    except Exception as e:
        print(f"❌ Error: {e}")


async def example_company_profile():
    """Example: Fetch company profile"""
    client = LinkedInJobClient(request_delay=2.0)
    
    try:
        print("🏢 Fetching company profile for Google...")
        profile = client.fetch_company_profile(company_name="Google")
        
        print(f"\n✅ Company: {profile.company_name}")
        print(f"   LinkedIn: {profile.company_url}")
        print(f"   Open Jobs: {profile.jobs_count}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


async def example_job_categories():
    """Example: List supported job categories"""
    client = LinkedInJobClient(request_delay=2.0)
    
    categories = client.list_job_categories()
    
    print("📋 Supported Job Categories:\n")
    print("Job Types:")
    for jtype in categories.get("job_types", []):
        print(f"  • {jtype}")
    
    print("\nExperience Levels:")
    for level in categories.get("experience_levels", []):
        print(f"  • {level}")


async def main():
    """Run all examples"""
    print("=" * 60)
    print("LinkedIn Job Search MCP Server - Examples")
    print("=" * 60)
    
    # Example 1: Search jobs
    print("\n[Example 1: Search for Jobs]")
    await example_search_jobs()
    
    # Example 2: Filter jobs
    print("\n[Example 2: Filter Jobs by Salary]")
    await example_filter_jobs()
    
    # Example 3: Company profile
    print("\n[Example 3: Fetch Company Profile]")
    await example_company_profile()
    
    # Example 4: List categories
    print("\n[Example 4: List Job Categories]")
    await example_job_categories()
    
    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    print("\nNote: These examples are for demonstration purposes.")
    print("In practice, use the MCP server with Claude/ChatGPT.\n")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
