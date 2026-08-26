import httpx

from sqlalchemy.orm import Session

from app.models.github_account import GitHubAccount
from app.models.github_repository import GitHubRepository
from app.models.github_commit import GitHubCommit

from datetime import datetime


GITHUB_API_BASE = "https://api.github.com"


async def sync_repositories(
    db: Session,
    github_account: GitHubAccount,
) -> int:
    headers = {
        "Authorization": f"Bearer {github_account.access_token}",
        "Accept": "application/vnd.github+json",
    }

    repositories = []

    async with httpx.AsyncClient() as client:
        page = 1

        while True:
            response = await client.get(
                f"{GITHUB_API_BASE}/user/repos",
                headers=headers,
                params={
                    "per_page": 100,
                    "page": page,
                    "affiliation": "owner,collaborator,organization_member",
                    "sort": "updated",
                },
            )

            if response.status_code != 200:
                raise RuntimeError(
                    f"GitHub repository fetch failed: "
                    f"{response.status_code} {response.text}"
                )

            page_data = response.json()

            if not page_data:
                break

            repositories.extend(page_data)

            if len(page_data) < 100:
                break

            page += 1

    synced_count = 0

    for repo_data in repositories:
        repository = (
            db.query(GitHubRepository)
            .filter(
                GitHubRepository.github_repo_id == repo_data["id"]
            )
            .first()
        )

        if repository:
            repository.name = repo_data["name"]
            repository.full_name = repo_data["full_name"]
            repository.url = repo_data["html_url"]
            repository.description = repo_data["description"]
            repository.created_at = (
                datetime.fromisoformat(
                    repo_data["created_at"].replace("Z", "+00:00")
                )
                if repo_data["created_at"]
                else None
            )

            repository.updated_at = (
                datetime.fromisoformat(
                    repo_data["updated_at"].replace("Z", "+00:00")
                )
                if repo_data["updated_at"]
                else None
            )
        else:
            repository = GitHubRepository(
                github_repo_id=repo_data["id"],
                github_account_id=github_account.id,
                name=repo_data["name"],
                full_name=repo_data["full_name"],
                url=repo_data["html_url"],
                description=repo_data["description"],
                created_at=repo_data["created_at"],
                updated_at=repo_data["updated_at"],
            )

            db.add(repository)

        synced_count += 1

    db.commit()

    return synced_count

async def sync_commits(
    db: Session,
    github_account: GitHubAccount,
) -> int:
    headers = {
        "Authorization": f"Bearer {github_account.access_token}",
        "Accept": "application/vnd.github+json",
    }

    synced_count = 0

    repositories = (
        db.query(GitHubRepository)
        .filter(
            GitHubRepository.github_account_id == github_account.id
        )
        .all()
    )

    async with httpx.AsyncClient() as client:
        for repository in repositories:
            owner, repo_name = repository.full_name.split("/", 1)

            page = 1

            while True:
                response = await client.get(
                    f"{GITHUB_API_BASE}/repos/{owner}/{repo_name}/commits",
                    headers=headers,
                    params={
                        "author": github_account.username,
                        "per_page": 100,
                        "page": page,
                    },
                )

                if response.status_code == 404:
                    break

                if response.status_code != 200:
                    raise RuntimeError(
                        f"GitHub commit fetch failed for "
                        f"{repository.full_name}: "
                        f"{response.status_code} {response.text}"
                    )

                commits = response.json()

                if not commits:
                    break

                for commit_data in commits:
                    sha = commit_data["sha"]

                    existing_commit = (
                        db.query(GitHubCommit)
                        .filter(
                            GitHubCommit.repository_id == repository.id,
                            GitHubCommit.github_commit_sha == sha,
                        )
                        .first()
                    )

                    if existing_commit:
                        continue

                    commit_info = commit_data["commit"]
                    author_info = commit_data.get("author")

                    commit = GitHubCommit(
                        github_commit_sha=sha,
                        repository_id=repository.id,
                        github_author_id=(
                            author_info["id"]
                            if author_info
                            else None
                        ),
                        author=(
                            author_info["login"]
                            if author_info
                            else commit_info["author"]["name"]
                        ),
                        message=commit_info["message"],
                        url=commit_data["html_url"],
                        committed_at=datetime.fromisoformat(
                            commit_info["author"]["date"].replace(
                                "Z",
                                "+00:00",
                            )
                        ),
                    )

                    db.add(commit)
                    synced_count += 1

                if len(commits) < 100:
                    break

                page += 1

    db.commit()

    return synced_count