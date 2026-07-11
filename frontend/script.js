const form = document.getElementById("resume-form");
const fileInput = document.getElementById("resume-file");
const dropZone = document.getElementById("drop-zone");
const selectedFileBox = document.getElementById("selected-file");
const fileNameElement = document.getElementById("file-name");
const fileSizeElement = document.getElementById("file-size");
const fileTypeIcon = document.querySelector(".file-type-icon");
const removeFileButton = document.getElementById("remove-file");

const parseModeButton = document.getElementById("parse-mode-button");
const matchModeButton = document.getElementById("match-mode-button");
const jobDescriptionSection = document.getElementById(
    "job-description-section"
);
const jobDescriptionInput = document.getElementById(
    "job-description"
);
const characterCount = document.getElementById("character-count");

const analyzeButton = document.getElementById("analyze-button");
const buttonText = document.getElementById("button-text");
const buttonLoader = document.getElementById("button-loader");
const statusMessage = document.getElementById("status-message");
const resultsSection = document.getElementById("results-section");

const atsSection = document.getElementById("ats-section");
const atsScoreValue = document.getElementById("ats-score-value");
const atsRecommendation = document.getElementById(
    "ats-recommendation"
);
const atsSummary = document.getElementById("ats-summary");
const skillMatchScore = document.getElementById(
    "skill-match-score"
);
const keywordMatchScore = document.getElementById(
    "keyword-match-score"
);
const profileScore = document.getElementById("profile-score");

const matchedSkillsContainer = document.getElementById(
    "matched-skills-container"
);
const missingSkillsContainer = document.getElementById(
    "missing-skills-container"
);
const matchedKeywordsContainer = document.getElementById(
    "matched-keywords-container"
);
const missingKeywordsContainer = document.getElementById(
    "missing-keywords-container"
);

const candidateGrid = document.getElementById("candidate-grid");
const skillsContainer = document.getElementById("skills-container");
const entitiesContainer = document.getElementById(
    "entities-container"
);
const educationContainer = document.getElementById(
    "education-container"
);
const experienceContainer = document.getElementById(
    "experience-container"
);
const projectsContainer = document.getElementById(
    "projects-container"
);
const jsonOutput = document.getElementById("json-output");

const downloadJsonButton = document.getElementById(
    "download-json"
);
const toggleJsonButton = document.getElementById("toggle-json");

const allowedExtensions = [".pdf", ".docx"];
const maximumFileSize = 10 * 1024 * 1024;

let selectedFile = null;
let parsedResumeData = null;
let analysisMode = "parse";


parseModeButton.addEventListener("click", () => {
    setAnalysisMode("parse");
});


matchModeButton.addEventListener("click", () => {
    setAnalysisMode("match");
});


jobDescriptionInput.addEventListener("input", () => {
    const length = jobDescriptionInput.value.length;

    characterCount.textContent =
        `${length} character${length === 1 ? "" : "s"}`;

    updateAnalyzeButtonState();
});


fileInput.addEventListener("change", () => {
    const file = fileInput.files[0];

    if (file) {
        setSelectedFile(file);
    }
});


dropZone.addEventListener("dragover", (event) => {
    event.preventDefault();
    dropZone.classList.add("drag-over");
});


dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("drag-over");
});


dropZone.addEventListener("drop", (event) => {
    event.preventDefault();
    dropZone.classList.remove("drag-over");

    const file = event.dataTransfer.files[0];

    if (file) {
        setSelectedFile(file);
    }
});


removeFileButton.addEventListener("click", () => {
    resetSelectedFile();
});


form.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (!selectedFile) {
        showStatus(
            "Select a PDF or DOCX resume before analyzing.",
            "error"
        );

        return;
    }

    if (
        analysisMode === "match"
        && !jobDescriptionInput.value.trim()
    ) {
        showStatus(
            "Paste a job description before calculating the ATS score.",
            "error"
        );

        return;
    }

    await uploadResume();
});


toggleJsonButton.addEventListener("click", () => {
    const isHidden = jsonOutput.classList.contains("hidden");

    jsonOutput.classList.toggle("hidden");

    toggleJsonButton.textContent = isHidden
        ? "Hide JSON"
        : "Show JSON";
});


downloadJsonButton.addEventListener("click", () => {
    if (!parsedResumeData) {
        return;
    }

    const jsonContent = JSON.stringify(
        parsedResumeData,
        null,
        2
    );

    const blob = new Blob(
        [jsonContent],
        {
            type: "application/json",
        }
    );

    const url = URL.createObjectURL(blob);
    const downloadLink = document.createElement("a");

    const originalFilename =
        parsedResumeData.metadata?.original_filename
        || "parsed_resume";

    const filenameWithoutExtension = originalFilename.replace(
        /\.[^/.]+$/,
        ""
    );

    const suffix = parsedResumeData.job_match
        ? "_ats_analysis.json"
        : "_parsed.json";

    downloadLink.href = url;
    downloadLink.download =
        `${filenameWithoutExtension}${suffix}`;

    document.body.appendChild(downloadLink);
    downloadLink.click();
    downloadLink.remove();

    URL.revokeObjectURL(url);
});


function setAnalysisMode(mode) {
    analysisMode = mode;

    const isMatchMode = mode === "match";

    parseModeButton.classList.toggle(
        "active",
        !isMatchMode
    );

    matchModeButton.classList.toggle(
        "active",
        isMatchMode
    );

    jobDescriptionSection.classList.toggle(
        "hidden",
        !isMatchMode
    );

    buttonText.textContent = isMatchMode
        ? "Calculate ATS Match"
        : "Analyze Resume";

    updateAnalyzeButtonState();
    hideStatus();
}


function setSelectedFile(file) {
    const extension = getFileExtension(file.name);

    if (!allowedExtensions.includes(extension)) {
        resetSelectedFile();

        showStatus(
            "Unsupported file type. Upload only PDF or DOCX files.",
            "error"
        );

        return;
    }

    if (file.size === 0) {
        resetSelectedFile();

        showStatus(
            "The selected file is empty.",
            "error"
        );

        return;
    }

    if (file.size > maximumFileSize) {
        resetSelectedFile();

        showStatus(
            "The selected file exceeds the 10 MB limit.",
            "error"
        );

        return;
    }

    selectedFile = file;

    fileNameElement.textContent = file.name;
    fileSizeElement.textContent = formatFileSize(file.size);
    fileTypeIcon.textContent =
        extension === ".pdf" ? "PDF" : "DOCX";

    selectedFileBox.classList.remove("hidden");

    updateAnalyzeButtonState();
    hideStatus();
}


function resetSelectedFile() {
    selectedFile = null;
    fileInput.value = "";

    selectedFileBox.classList.add("hidden");

    updateAnalyzeButtonState();
}


function updateAnalyzeButtonState() {
    const hasResume = Boolean(selectedFile);

    const hasJobDescription =
        analysisMode === "parse"
        || Boolean(jobDescriptionInput.value.trim());

    analyzeButton.disabled =
        !hasResume || !hasJobDescription;
}


async function uploadResume() {
    setLoadingState(true);
    hideStatus();

    const formData = new FormData();
    formData.append("file", selectedFile);

    let endpoint = "/parse-resume";

    if (analysisMode === "match") {
        endpoint = "/match-resume";

        formData.append(
            "job_description",
            jobDescriptionInput.value.trim()
        );
    }

    try {
        const response = await fetch(
            endpoint,
            {
                method: "POST",
                body: formData,
            }
        );

        const responseData = await response.json();

        if (!response.ok) {
            throw new Error(
                responseData.detail
                || "Resume analysis failed."
            );
        }

        parsedResumeData = responseData.data;

        renderResults(parsedResumeData);

        showStatus(
            responseData.message
            || "Resume analyzed successfully.",
            "success"
        );

        resultsSection.classList.remove("hidden");

        resultsSection.scrollIntoView({
            behavior: "smooth",
            block: "start",
        });
    } catch (error) {
        resultsSection.classList.add("hidden");

        showStatus(
            error.message
            || "An unexpected error occurred.",
            "error"
        );
    } finally {
        setLoadingState(false);
    }
}


function renderResults(data) {
    renderATSResult(data.job_match);

    renderCandidate(
        data.candidate || {}
    );

    renderSkills(
        data.skills?.all_skills || []
    );

    renderEntities(
        data.entities || {}
    );

    renderEducation(
        data.structured_data?.education || []
    );

    renderExperience(
        data.structured_data?.experience || []
    );

    renderProjects(
        data.structured_data?.projects || []
    );

    jsonOutput.textContent = JSON.stringify(
        data,
        null,
        2
    );
}


function renderATSResult(jobMatch) {
    if (!jobMatch) {
        atsSection.classList.add("hidden");
        return;
    }

    atsSection.classList.remove("hidden");

    atsScoreValue.textContent =
        Math.round(jobMatch.ats_score ?? 0);

    atsRecommendation.textContent =
        jobMatch.recommendation || "Not calculated";

    atsSummary.textContent =
        createATSSummary(jobMatch);

    skillMatchScore.textContent =
        `${jobMatch.skill_match_percentage ?? 0}%`;

    keywordMatchScore.textContent =
        `${jobMatch.keyword_match_percentage ?? 0}%`;

    profileScore.textContent =
        `${jobMatch.profile_completeness_percentage ?? 0}%`;

    renderTagList(
        matchedSkillsContainer,
        jobMatch.matched_skills || [],
        "No matched skills detected."
    );

    renderTagList(
        missingSkillsContainer,
        jobMatch.missing_skills || [],
        "No missing skills detected."
    );

    renderKeywordList(
        matchedKeywordsContainer,
        jobMatch.matched_keywords || [],
        "No matched keywords detected."
    );

    renderKeywordList(
        missingKeywordsContainer,
        jobMatch.missing_keywords || [],
        "No missing keywords detected."
    );
}


function createATSSummary(jobMatch) {
    const matchedCount =
        jobMatch.matched_skills?.length || 0;

    const missingCount =
        jobMatch.missing_skills?.length || 0;

    return (
        `${matchedCount} required skills matched and `
        + `${missingCount} skills are currently missing.`
    );
}


function renderCandidate(candidate) {
    candidateGrid.innerHTML = "";

    const fields = [
        ["Name", candidate.name],
        ["Email", candidate.email],
        ["Phone", candidate.phone],
        ["LinkedIn", candidate.linkedin],
        ["GitHub", candidate.github],
        ["Portfolio", candidate.portfolio],
    ];

    fields.forEach(([label, value]) => {
        const item = document.createElement("div");
        item.className = "candidate-item";

        const labelElement = document.createElement("span");
        labelElement.textContent = label;

        item.appendChild(labelElement);

        if (
            value
            && (
                value.startsWith("http://")
                || value.startsWith("https://")
            )
        ) {
            const link = document.createElement("a");

            link.href = value;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = value;

            item.appendChild(link);
        } else {
            const content = document.createElement("strong");

            content.textContent =
                value || "Not detected";

            item.appendChild(content);
        }

        candidateGrid.appendChild(item);
    });
}


function renderSkills(skills) {
    renderTagList(
        skillsContainer,
        skills,
        "No skills detected."
    );
}


function renderTagList(
    container,
    values,
    emptyMessage
) {
    container.innerHTML = "";

    if (!values.length) {
        container.innerHTML =
            `<p class="empty-message">${emptyMessage}</p>`;

        return;
    }

    values.forEach((value) => {
        const tag = document.createElement("span");

        tag.className = "skill-tag";
        tag.textContent = value;

        container.appendChild(tag);
    });
}


function renderKeywordList(
    container,
    values,
    emptyMessage
) {
    container.innerHTML = "";

    if (!values.length) {
        container.innerHTML =
            `<p class="empty-message">${emptyMessage}</p>`;

        return;
    }

    values.forEach((value) => {
        const item = document.createElement("span");

        item.className = "keyword-item";
        item.textContent = value;

        container.appendChild(item);
    });
}


function renderEntities(entities) {
    entitiesContainer.innerHTML = "";

    const fields = [
        ["Organizations", entities.organizations],
        ["Companies", entities.companies],
        ["Universities", entities.universities],
        ["Degrees", entities.degrees],
        ["Job Titles", entities.job_titles],
        ["Locations", entities.locations],
    ];

    fields.forEach(([label, values]) => {
        const wrapper = document.createElement("div");
        wrapper.className = "entity-line";

        const title = document.createElement("strong");
        title.textContent = label;

        const content = document.createElement("span");

        content.textContent =
            Array.isArray(values) && values.length
                ? values.join(", ")
                : "Not detected";

        wrapper.appendChild(title);
        wrapper.appendChild(content);

        entitiesContainer.appendChild(wrapper);
    });
}


function renderEducation(records) {
    educationContainer.innerHTML = "";

    if (!records.length) {
        educationContainer.innerHTML =
            '<p class="empty-message">No education records detected.</p>';

        return;
    }

    records.forEach((record) => {
        const entry = document.createElement("div");
        entry.className = "result-entry";

        const degree = document.createElement("strong");

        degree.textContent =
            record.degree || "Degree not detected";

        entry.appendChild(degree);

        entry.appendChild(
            createParagraph(
                record.institution
                || "Institution not detected"
            )
        );

        if (record.dates) {
            entry.appendChild(
                createParagraph(record.dates)
            );
        }

        if (record.details?.length) {
            entry.appendChild(
                createList(record.details)
            );
        }

        educationContainer.appendChild(entry);
    });
}


function renderExperience(records) {
    experienceContainer.innerHTML = "";

    if (!records.length) {
        experienceContainer.innerHTML =
            '<p class="empty-message">No experience records detected.</p>';

        return;
    }

    records.forEach((record) => {
        const entry = document.createElement("div");
        entry.className = "result-entry";

        const title = document.createElement("strong");

        title.textContent = [
            record.job_title,
            record.company,
        ].filter(Boolean).join(" · ")
            || "Experience record";

        entry.appendChild(title);

        if (record.dates) {
            entry.appendChild(
                createParagraph(record.dates)
            );
        }

        if (record.location) {
            entry.appendChild(
                createParagraph(record.location)
            );
        }

        if (record.description?.length) {
            entry.appendChild(
                createList(record.description)
            );
        }

        experienceContainer.appendChild(entry);
    });
}


function renderProjects(projects) {
    projectsContainer.innerHTML = "";

    if (!projects.length) {
        projectsContainer.innerHTML =
            '<p class="empty-message">No projects detected.</p>';

        return;
    }

    projects.forEach((project) => {
        const item = document.createElement("div");
        item.className = "project-item";

        const title = document.createElement("h5");

        title.textContent =
            project.title || "Untitled project";

        item.appendChild(title);

        if (project.description?.length) {
            item.appendChild(
                createList(project.description)
            );
        }

        projectsContainer.appendChild(item);
    });
}


function createParagraph(text) {
    const paragraph = document.createElement("p");
    paragraph.textContent = text;

    return paragraph;
}


function createList(values) {
    const list = document.createElement("ul");

    values.forEach((value) => {
        const item = document.createElement("li");

        item.textContent = value;

        list.appendChild(item);
    });

    return list;
}


function showStatus(message, type) {
    statusMessage.textContent = message;

    statusMessage.className =
        `status-message ${type}`;
}


function hideStatus() {
    statusMessage.className =
        "status-message hidden";

    statusMessage.textContent = "";
}


function setLoadingState(isLoading) {
    analyzeButton.disabled =
        isLoading
        || !selectedFile
        || (
            analysisMode === "match"
            && !jobDescriptionInput.value.trim()
        );

    buttonText.classList.toggle(
        "hidden",
        isLoading
    );

    buttonLoader.classList.toggle(
        "hidden",
        !isLoading
    );
}


function getFileExtension(filename) {
    const lastDotIndex = filename.lastIndexOf(".");

    if (lastDotIndex === -1) {
        return "";
    }

    return filename
        .slice(lastDotIndex)
        .toLowerCase();
}


function formatFileSize(bytes) {
    if (bytes < 1024) {
        return `${bytes} bytes`;
    }

    if (bytes < 1024 * 1024) {
        return `${(bytes / 1024).toFixed(1)} KB`;
    }

    return `${(
        bytes
        / (1024 * 1024)
    ).toFixed(2)} MB`;
}