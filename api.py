import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from resume_analyzer import ResumeParser


BASE_DIRECTORY = Path(
    __file__
).resolve().parent

UPLOAD_DIRECTORY = (
    BASE_DIRECTORY
    / "uploads"
)

FRONTEND_DIRECTORY = (
    BASE_DIRECTORY
    / "frontend"
)

UPLOAD_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True,
)

FRONTEND_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True,
)

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
}

MAX_FILE_SIZE = (
    10
    * 1024
    * 1024
)


app = FastAPI(
    title="Automated Resume Analyzer API",
    description=(
        "Upload and parse PDF or DOCX resumes, "
        "extract structured candidate information, "
        "and calculate ATS job-description compatibility."
    ),
    version="2.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.mount(
    "/static",
    StaticFiles(
        directory=str(
            FRONTEND_DIRECTORY
        )
    ),
    name="static",
)


resume_parser = ResumeParser()


@app.get(
    "/",
    response_class=FileResponse,
)
def frontend_home():
    """
    Serve the frontend.
    """

    index_file = (
        FRONTEND_DIRECTORY
        / "index.html"
    )

    if not index_file.exists():
        raise HTTPException(
            status_code=404,
            detail=(
                "Frontend index.html file "
                "was not found."
            ),
        )

    return FileResponse(
        path=index_file,
        media_type="text/html",
    )


@app.get("/api")
def api_information():
    """
    Return API information.
    """

    return {
        "message": (
            "Automated Resume Analyzer "
            "API is running."
        ),
        "version": "2.0.0",
        "documentation": "/docs",
        "frontend": "/",
        "supported_formats": [
            "PDF",
            "DOCX",
        ],
        "maximum_file_size_mb": 10,
        "features": [
            "Resume parsing",
            "Custom NER",
            "Skill extraction",
            "ATS job matching",
        ],
    }


@app.get("/health")
def health_check():
    """
    Check API health.
    """

    return {
        "status": "healthy",
        "service": (
            "Automated Resume Analyzer"
        ),
    }


async def save_uploaded_resume(
    file: UploadFile,
) -> tuple[
    Path,
    str,
    int,
]:
    """
    Validate and temporarily save an uploaded resume.
    """

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail=(
                "Uploaded file must "
                "have a filename."
            ),
        )

    original_filename = Path(
        file.filename
    ).name

    extension = Path(
        original_filename
    ).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file format. "
                "Only PDF and DOCX files "
                "are supported."
            ),
        )

    unique_filename = (
        f"{uuid.uuid4().hex}_"
        f"{original_filename}"
    )

    temporary_file_path = (
        UPLOAD_DIRECTORY
        / unique_filename
    )

    with temporary_file_path.open(
        "wb"
    ) as temporary_file:
        shutil.copyfileobj(
            file.file,
            temporary_file,
        )

    file_size = (
        temporary_file_path
        .stat()
        .st_size
    )

    if file_size == 0:
        temporary_file_path.unlink(
            missing_ok=True
        )

        raise HTTPException(
            status_code=400,
            detail=(
                "The uploaded file "
                "is empty."
            ),
        )

    if file_size > MAX_FILE_SIZE:
        temporary_file_path.unlink(
            missing_ok=True
        )

        raise HTTPException(
            status_code=413,
            detail=(
                "The uploaded file is too large. "
                "Maximum allowed size is 10 MB."
            ),
        )

    return (
        temporary_file_path,
        original_filename,
        file_size,
    )


@app.post("/parse-resume")
async def parse_resume(
    file: UploadFile = File(...),
):
    """
    Parse a PDF or DOCX resume.
    """

    temporary_file_path = None

    try:
        (
            temporary_file_path,
            original_filename,
            file_size,
        ) = await save_uploaded_resume(
            file
        )

        result = resume_parser.parse_file(
            str(
                temporary_file_path
            )
        )

        result["metadata"][
            "original_filename"
        ] = original_filename

        result["metadata"][
            "uploaded_file_size_bytes"
        ] = file_size

        return {
            "success": True,
            "message": (
                "Resume parsed successfully."
            ),
            "data": result,
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=(
                "An unexpected error occurred: "
                f"{error}"
            ),
        ) from error

    finally:
        await file.close()

        if (
            temporary_file_path
            and temporary_file_path.exists()
        ):
            temporary_file_path.unlink()


@app.post("/match-resume")
async def match_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...),
):
    """
    Parse a resume and compare it with a job description.
    """

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail=(
                "Job description "
                "cannot be empty."
            ),
        )

    temporary_file_path = None

    try:
        (
            temporary_file_path,
            original_filename,
            file_size,
        ) = await save_uploaded_resume(
            file
        )

        result = resume_parser.parse_file(
            file_path=str(
                temporary_file_path
            ),
            job_description=job_description,
        )

        result["metadata"][
            "original_filename"
        ] = original_filename

        result["metadata"][
            "uploaded_file_size_bytes"
        ] = file_size

        return {
            "success": True,
            "message": (
                "Resume analyzed and matched "
                "successfully."
            ),
            "data": result,
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=(
                "An unexpected error occurred: "
                f"{error}"
            ),
        ) from error

    finally:
        await file.close()

        if (
            temporary_file_path
            and temporary_file_path.exists()
        ):
            temporary_file_path.unlink()