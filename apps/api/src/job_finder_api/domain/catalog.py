from enum import StrEnum
from typing import Final

from pydantic import BaseModel, ConfigDict


class TechnologyId(StrEnum):
    NODE_JS = "node-js"
    NEXT_JS = "next-js"
    TYPESCRIPT = "typescript"
    JAVASCRIPT = "javascript"
    REACT = "react"
    PYTHON = "python"
    DJANGO = "django"
    FASTAPI = "fastapi"
    JAVA = "java"
    SPRING = "spring"
    C_SHARP = "c-sharp"
    DOTNET = "dotnet"
    PHP = "php"
    LARAVEL = "laravel"
    GO = "go"
    RUBY = "ruby"
    RAILS = "rails"
    ANGULAR = "angular"
    VUE = "vue"
    FLUTTER = "flutter"
    REACT_NATIVE = "react-native"
    AWS = "aws"
    AZURE = "azure"
    GCP = "gcp"
    DOCKER = "docker"
    KUBERNETES = "kubernetes"
    POSTGRESQL = "postgresql"


class Technology(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: TechnologyId
    label: str
    aliases: tuple[str, ...]


TECHNOLOGIES: Final[tuple[Technology, ...]] = (
    Technology(id=TechnologyId.NODE_JS, label="Node.js", aliases=("node.js", "nodejs", "node js")),
    Technology(id=TechnologyId.NEXT_JS, label="Next.js", aliases=("next.js", "nextjs", "next js")),
    Technology(id=TechnologyId.TYPESCRIPT, label="TypeScript", aliases=("typescript",)),
    Technology(id=TechnologyId.JAVASCRIPT, label="JavaScript", aliases=("javascript",)),
    Technology(id=TechnologyId.REACT, label="React", aliases=("react", "react.js", "reactjs")),
    Technology(id=TechnologyId.PYTHON, label="Python", aliases=("python",)),
    Technology(id=TechnologyId.DJANGO, label="Django", aliases=("django",)),
    Technology(id=TechnologyId.FASTAPI, label="FastAPI", aliases=("fastapi", "fast api")),
    Technology(id=TechnologyId.JAVA, label="Java", aliases=("java",)),
    Technology(id=TechnologyId.SPRING, label="Spring", aliases=("spring", "spring boot")),
    Technology(id=TechnologyId.C_SHARP, label="C#", aliases=("c#", "c sharp")),
    Technology(id=TechnologyId.DOTNET, label=".NET", aliases=(".net", "dotnet", "asp.net")),
    Technology(id=TechnologyId.PHP, label="PHP", aliases=("php",)),
    Technology(id=TechnologyId.LARAVEL, label="Laravel", aliases=("laravel",)),
    Technology(id=TechnologyId.GO, label="Go", aliases=("golang", "go language")),
    Technology(id=TechnologyId.RUBY, label="Ruby", aliases=("ruby",)),
    Technology(id=TechnologyId.RAILS, label="Ruby on Rails", aliases=("ruby on rails", "rails")),
    Technology(id=TechnologyId.ANGULAR, label="Angular", aliases=("angular",)),
    Technology(id=TechnologyId.VUE, label="Vue.js", aliases=("vue.js", "vuejs", "vue js")),
    Technology(id=TechnologyId.FLUTTER, label="Flutter", aliases=("flutter",)),
    Technology(
        id=TechnologyId.REACT_NATIVE,
        label="React Native",
        aliases=("react native", "react-native"),
    ),
    Technology(id=TechnologyId.AWS, label="AWS", aliases=("aws", "amazon web services")),
    Technology(id=TechnologyId.AZURE, label="Azure", aliases=("azure",)),
    Technology(id=TechnologyId.GCP, label="Google Cloud", aliases=("gcp", "google cloud")),
    Technology(id=TechnologyId.DOCKER, label="Docker", aliases=("docker",)),
    Technology(id=TechnologyId.KUBERNETES, label="Kubernetes", aliases=("kubernetes", "k8s")),
    Technology(id=TechnologyId.POSTGRESQL, label="PostgreSQL", aliases=("postgresql", "postgres")),
)

TECHNOLOGY_BY_ID: Final[dict[TechnologyId, Technology]] = {
    technology.id: technology for technology in TECHNOLOGIES
}
