from pydantic import BaseModel

class GitHubOwner(BaseModel):
    login: str

class GitHubRepository(BaseModel):
    name: str
    full_name: str
    description: str | None = None
    html_url: str
    private: bool
    default_branch: str
    stargazers_count: int
    forks_count: int
    open_issues_count: int
    owner: GitHubOwner