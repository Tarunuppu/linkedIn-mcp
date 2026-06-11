"""
LinkedIn Job Search MCP Server

FastMCP implementation for MCP >= 1.25.x
"""

import json
import logging
import os

from mcp.server.fastmcp import FastMCP

from linkedin_client import LinkedInJobClient

# -----------------------------------------------------------------------------
# Logging
# -----------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# -----------------------------------------------------------------------------
# MCP Server
# -----------------------------------------------------------------------------

mcp = FastMCP("linkedin-job-search-mcp")

# -----------------------------------------------------------------------------
# LinkedIn Client
# -----------------------------------------------------------------------------

REQUEST_DELAY = float(
    os.getenv("LINKEDIN_REQUEST_DELAY", "2.0")
)

linkedin_client = LinkedInJobClient(
    request_delay=REQUEST_DELAY
)

logger.info(
    "LinkedIn Job Search MCP Server initialized "
    f"with {REQUEST_DELAY}s request delay"
)

# -----------------------------------------------------------------------------
# Tools
# -----------------------------------------------------------------------------


@mcp.tool()
async def search_jobs(
    keywords: str,
    location: str = "United States",
    job_type: str | None = None,
    experience_level: str | None = None,
    hours_old: int | None = None,
    limit: int = 25,
) -> str:
    """
    Search for jobs on LinkedIn.

    Args:
        keywords: Job search keywords such as "Python Developer".
        location: Job location.
        job_type: Optional job type filter.
        experience_level: Optional experience level filter.
        hours_old: Return jobs posted within the last N hours.
        limit: Maximum number of jobs to return.
    """

    if not keywords.strip():
        raise ValueError("keywords cannot be empty")

    logger.info(
        f"Searching jobs: keywords={keywords}, "
        f"location={location}, limit={limit}"
    )

    jobs = linkedin_client.search_jobs(
        keywords=keywords,
        location=location,
        job_type=job_type,
        experience_level=experience_level,
        hours_old=hours_old,
        limit=limit,
    )

    if not jobs:
        return f"No jobs found for '{keywords}' in {location}"

    result_lines = [
        f"Found {len(jobs)} jobs for '{keywords}' in {location}",
        "",
    ]

    for idx, job in enumerate(jobs, start=1):
        salary_str = ""

        if job.salary_min or job.salary_max:
            salary_parts = []

            if job.salary_min:
                salary_parts.append(
                    f"${job.salary_min:,.0f}"
                )

            if job.salary_max:
                salary_parts.append(
                    f"${job.salary_max:,.0f}"
                )

            salary_str = (
                f" [{' - '.join(salary_parts)}]"
            )

        result_lines.append(
            f"{idx}. {job.title} "
            f"at {job.company} "
            f"({job.location}){salary_str}"
        )

        result_lines.append(
            f"   Job ID: {job.job_id}"
        )

        result_lines.append(
            f"   URL: {job.job_url}"
        )

        if job.job_type:
            result_lines.append(
                f"   Type: {job.job_type}"
            )

        if job.date_posted:
            result_lines.append(
                f"   Posted: {job.date_posted}"
            )

        result_lines.append("")

    return "\n".join(result_lines)


@mcp.tool()
async def get_job_details(
    job_id: str,
    job_url: str,
) -> str:
    """
    Get detailed information for a specific job.

    Args:
        job_id: Job identifier returned from search_jobs.
        job_url: LinkedIn job URL.
    """

    if not job_id.strip():
        raise ValueError("job_id is required")

    if not job_url.strip():
        raise ValueError("job_url is required")

    logger.info(
        f"Fetching job details: {job_id}"
    )

    details = linkedin_client.get_job_details(
        job_id=job_id,
        job_url=job_url,
    )

    return json.dumps(
        details,
        indent=2,
        default=str,
    )


@mcp.tool()
async def fetch_company_profile(
    company_name: str,
) -> str:
    """
    Fetch company profile information.

    Args:
        company_name: Company name.
    """

    if not company_name.strip():
        raise ValueError(
            "company_name is required"
        )

    logger.info(
        f"Fetching company profile: "
        f"{company_name}"
    )

    profile = (
        linkedin_client.fetch_company_profile(
            company_name=company_name
        )
    )

    return (
        f"Company Profile\n\n"
        f"Company: {profile.company_name}\n"
        f"LinkedIn URL: {profile.company_url}\n"
        f"Open Jobs: {profile.jobs_count}"
    )


@mcp.tool()
async def list_job_categories() -> str:
    """
    List supported job categories and experience levels.
    """

    categories = (
        linkedin_client.list_job_categories()
    )

    lines = ["Supported Job Categories", ""]

    lines.append("Job Types:")

    for job_type in categories.get(
        "job_types",
        []
    ):
        lines.append(f"  - {job_type}")

    lines.append("")
    lines.append("Experience Levels:")

    for level in categories.get(
        "experience_levels",
        []
    ):
        lines.append(f"  - {level}")

    note = categories.get("note")

    if note:
        lines.append("")
        lines.append(f"Note: {note}")

    return "\n".join(lines)


# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------

def main() -> None:
    logger.info(
        "Starting LinkedIn Job Search MCP Server..."
    )

    logger.info(
        f"Request delay: {REQUEST_DELAY} seconds"
    )

    mcp.run()


if __name__ == "__main__":
    main()