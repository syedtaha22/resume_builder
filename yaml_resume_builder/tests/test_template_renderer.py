"""Tests for the template_renderer module."""

import pytest
from pytest import LogCaptureFixture

from yaml_resume_builder.template_renderer import escape_latex, render_template


def test_escape_latex() -> None:
    """Test escaping LaTeX special characters."""
    # Test with special characters
    text = "This is a test with special characters: & % $ # _ { } ~ ^ \\"
    escaped = escape_latex(text)

    # Check that the function returns a string
    assert isinstance(escaped, str)

    # Check that special characters are escaped correctly
    assert r"\&" in escaped  # & -> \&
    assert r"\%" in escaped  # % -> \%
    assert r"\$" in escaped  # $ -> \$
    assert r"\#" in escaped  # # -> \#
    assert r"\_" in escaped  # _ -> \_
    assert r"\{" in escaped  # { -> \{
    assert r"\}" in escaped  # } -> \}
    assert r"\textasciitilde{}" in escaped  # ~ -> \textasciitilde{}
    assert r"\textasciicircum{}" in escaped  # ^ -> \textasciicircum{}

    # Check that backslash is properly escaped
    assert "textbackslash" in escaped
    # Just check that the original backslash is gone or properly escaped
    assert "\\" not in escaped or "\\textbackslash" in escaped

    # Test with non-string input (now converts to string)
    assert escape_latex(123) == "123"
    assert escape_latex(None) == "None"
    assert escape_latex([]) == "[]"
    assert escape_latex({}) == "\\{\\}"  # Curly braces are escaped in LaTeX


def test_render_template() -> None:
    """Test rendering a LaTeX template with data."""
    # Test data
    data = {
        "name": "Test User",
        "contact": {
            "phone": "555-123-4567",
            "email": "test@example.com",
            "linkedin": "testuser",
            "github": "testuser",
        },
        "education": [
            {
                "school": "Test University",
                "location": "Test City, TX",
                "degree": "Bachelor of Science in Computer Science",
                "dates": "2020 - 2024",
            }
        ],
        "experience": [],
        "projects": [],
        "skills": [],
    }

    # Render the template
    rendered = render_template(data)

    # Check that the rendered template is a string
    assert isinstance(rendered, str)

    # Check that the data is correctly inserted
    assert "Test User" in rendered
    assert "555-123-4567" in rendered
    assert "test@example.com" in rendered
    assert "testuser" in rendered
    assert "Test University" in rendered
    assert "Test City, TX" in rendered
    assert "Bachelor of Science in Computer Science" in rendered
    assert "2020 - 2024" in rendered


def test_render_template_with_experience() -> None:
    """Test rendering a template with experience data."""
    # Test data with experience
    data = {
        "name": "Test User",
        "contact": {
            "phone": "555-123-4567",
            "email": "test@example.com",
            "linkedin": "testuser",
            "github": "testuser",
        },
        "education": [],
        "experience": [
            {
                "company": "Test Company",
                "role": "Software Engineer",
                "location": "Test City, CA",
                "dates": "2020 - Present",
                "bullets": [
                    "Developed feature X",
                    "Implemented system Y",
                    "Improved performance by Z%",
                ],
            }
        ],
        "projects": [],
        "skills": [],
    }

    # Render the template
    rendered = render_template(data)

    # Check that the experience data is correctly inserted
    assert "Test Company" in rendered
    assert "Software Engineer" in rendered
    assert "Test City, CA" in rendered
    assert "2020 - Present" in rendered
    assert "Developed feature X" in rendered
    assert "Implemented system Y" in rendered

    # The % character is escaped in LaTeX, so we need to check for Z\%
    assert "Improved performance by Z\\%" in rendered


def test_render_template_with_projects() -> None:
    """Test rendering a template with projects data."""
    # Test data with projects
    data = {
        "name": "Test User",
        "contact": {
            "phone": "555-123-4567",
            "email": "test@example.com",
            "linkedin": "testuser",
            "github": "testuser",
        },
        "education": [],
        "experience": [],
        "projects": [
            {
                "name": "Test Project",
                "link": "https://github.com/testuser/test-project",
                "description": [
                    "Built a web application",
                    "Used React and Node.js",
                    "Implemented CI/CD pipeline",
                ],
            },
            {
                "name": "Another Project",
                "link": "",  # Test with empty link
                "description": [
                    "Created a mobile app",
                    "Used Flutter",
                ],
            },
        ],
        "skills": [],
    }

    # Render the template
    rendered = render_template(data)

    # Check that the projects data is correctly inserted
    assert "Test Project" in rendered
    assert "https://github.com/testuser/test-project" in rendered
    assert "Built a web application" in rendered
    assert "Used React and Node.js" in rendered
    assert "Implemented CI/CD pipeline" in rendered

    assert "Another Project" in rendered
    assert "Created a mobile app" in rendered
    assert "Used Flutter" in rendered


def test_render_template_with_projects_technologies_and_dates() -> None:
    """Test rendering a template with projects that have technologies and dates."""
    # Test data with projects including technologies and dates
    data = {
        "name": "Test User",
        "contact": {
            "phone": "555-123-4567",
            "email": "test@example.com",
            "linkedin": "testuser",
            "github": "testuser",
        },
        "education": [],
        "experience": [],
        "projects": [
            {
                "name": "Gitlytics",
                "technologies": "Python, Flask, React, PostgreSQL, Docker",
                "date": "June 2020 - Present",
                "link": "https://github.com/testuser/gitlytics",
                "description": [
                    "Developed a full-stack web application",
                    "Implemented GitHub OAuth",
                    "Visualized GitHub data to show collaboration",
                ],
            },
            {
                "name": "Simple Paintball",
                "technologies": "Spigot API, Java, Maven, TravisCI, Git",
                "date": "May 2018 - May 2020",
                "link": "",
                "description": [
                    "Developed a Minecraft server plugin",
                    "Published plugin gaining 2K+ downloads",
                ],
            },
            {
                "name": "Legacy Project",  # Test with missing technologies and date
                "link": "https://example.com",
                "description": [
                    "Created a legacy project",
                ],
            },
        ],
        "skills": [],
    }

    # Render the template
    rendered = render_template(data)

    # Check that the projects data is correctly inserted
    assert "Gitlytics" in rendered
    assert "Python, Flask, React, PostgreSQL, Docker" in rendered
    assert "June 2020 - Present" in rendered
    assert "Developed a full-stack web application" in rendered

    assert "Simple Paintball" in rendered
    assert "Spigot API, Java, Maven, TravisCI, Git" in rendered
    assert "May 2018 - May 2020" in rendered
    assert "Developed a Minecraft server plugin" in rendered

    # Check that legacy project without technologies and date still works
    assert "Legacy Project" in rendered
    assert "https://example.com" in rendered
    assert "Created a legacy project" in rendered


def test_render_template_with_projects_technologies_array() -> None:
    """Test rendering a template with projects that have technologies as arrays."""
    # Test data with projects including technologies as arrays (new format)
    data = {
        "name": "Test User",
        "contact": {
            "phone": "555-123-4567",
            "email": "test@example.com",
            "linkedin": "testuser",
            "github": "testuser",
        },
        "education": [],
        "experience": [],
        "projects": [
            {
                "name": "Gitlytics",
                "technologies": ["Python", "Flask", "React", "PostgreSQL", "Docker"],
                "date": "June 2020 - Present",
                "link": "https://github.com/testuser/gitlytics",
                "description": [
                    "Developed a full-stack web application",
                    "Implemented GitHub OAuth",
                    "Visualized GitHub data to show collaboration",
                ],
            },
            {
                "name": "Simple Paintball",
                "technologies": ["Spigot API", "Java", "Maven", "TravisCI", "Git"],
                "date": "May 2018 - May 2020",
                "link": "",
                "description": [
                    "Developed a Minecraft server plugin",
                    "Published plugin gaining 2K+ downloads",
                ],
            },
            {
                "name": "Mixed Format Project",  # Test with string format for backward compatibility
                "technologies": "Node.js, Express, MongoDB",
                "date": "2023",
                "description": [
                    "Built a REST API",
                ],
            },
        ],
        "skills": [],
    }

    # Render the template
    rendered = render_template(data)

    # Check that the projects data is correctly inserted
    assert "Gitlytics" in rendered
    assert "Python, Flask, React, PostgreSQL, Docker" in rendered
    assert "June 2020 - Present" in rendered
    assert "Developed a full-stack web application" in rendered

    assert "Simple Paintball" in rendered
    assert "Spigot API, Java, Maven, TravisCI, Git" in rendered
    assert "May 2018 - May 2020" in rendered
    assert "Developed a Minecraft server plugin" in rendered

    # Check that mixed format (string) still works
    assert "Mixed Format Project" in rendered
    assert "Node.js, Express, MongoDB" in rendered
    assert "Built a REST API" in rendered


def test_render_template_with_projects_edge_cases() -> None:
    """Test rendering a template with edge cases for project technologies."""
    # Test data with edge cases for technologies
    data = {
        "name": "Test User",
        "contact": {
            "phone": "555-123-4567",
            "email": "test@example.com",
            "linkedin": "testuser",
            "github": "testuser",
        },
        "education": [],
        "experience": [],
        "projects": [
            {
                "name": "Empty Array Project",
                "technologies": [],  # Empty array
                "date": "2023",
                "description": ["Built something"],
            },
            {
                "name": "Single Tech Project",
                "technologies": ["Python"],  # Single item array
                "date": "2023",
                "description": ["Built with Python"],
            },
            {
                "name": "No Tech Project",
                # No technologies field
                "date": "2023",
                "description": ["Built without tech info"],
            },
        ],
        "skills": [],
    }

    # Render the template
    rendered = render_template(data)

    # Check that projects are rendered correctly
    assert "Empty Array Project" in rendered
    assert "Single Tech Project" in rendered
    assert "Python" in rendered  # Single technology should appear
    assert "No Tech Project" in rendered


def test_render_template_with_extra_fields(caplog: LogCaptureFixture) -> None:
    """Test rendering a template with extra fields in the YAML data."""
    import logging

    caplog.set_level(logging.WARNING)

    # Test data with extra fields at various levels
    data = {
        "name": "Test User",
        "title": "Software Engineer",  # Extra field at root level
        "contact": {
            "phone": "555-123-4567",
            "email": "test@example.com",
            "linkedin": "testuser",
            "github": "testuser",
            "pronouns": "they/them",  # Extra field in contact
            "twitter": "@testuser",  # Extra field in contact
        },
        "education": [
            {
                "school": "Test University",
                "location": "Test City, TX",
                "degree": "Bachelor of Science in Computer Science",
                "dates": "2020 - 2024",
                "minor": "Mathematics",  # Extra field in education
                "honors": ["Dean's List", "Scholarship"],  # Extra field in education
            }
        ],
        "experience": [
            {
                "company": "Test Company",
                "role": "Software Engineer",
                "location": "Test City, CA",
                "dates": "2020 - Present",
                "description": ["Developed feature X"],
                "manager": "John Doe",  # Extra field in experience
                "team_size": 5,  # Extra field in experience
            }
        ],
        "projects": [
            {
                "name": "Test Project",
                "technologies": "Python, Django",
                "date": "2023",
                "link": "https://github.com/testuser/test-project",
                "description": ["Built a web application"],
                "status": "Completed",  # Extra field in project
                "collaborators": ["Jane Doe"],  # Extra field in project
            }
        ],
        "skills": [
            {
                "category": "Languages",
                "list": ["Python", "JavaScript"],
                "proficiency": ["Expert", "Intermediate"],  # Extra field in skills
            }
        ],
        "certifications": [  # New section with simple strings
            "AWS Certified Developer - Associate (2023)",
        ],
    }

    # Render the template
    rendered = render_template(data)

    # Check that the template is rendered correctly with the known fields
    assert "Test User" in rendered

    # Check that warnings were logged for extra fields
    assert "Unknown field 'title' at root level" in caplog.text
    # Note: 'certifications' is now a known field, so no warning expected
    assert "Unknown field 'pronouns' in contact section" in caplog.text
    assert "Unknown field 'twitter' in contact section" in caplog.text
    assert "Unknown field 'minor' in education entry" in caplog.text
    assert "Unknown field 'honors' in education entry" in caplog.text
    assert "Unknown field 'manager' in experience entry" in caplog.text
    assert "Unknown field 'team_size' in experience entry" in caplog.text
    assert "Unknown field 'status' in project entry" in caplog.text
    assert "Unknown field 'collaborators' in project entry" in caplog.text
    assert "Unknown field 'proficiency' in skills entry" in caplog.text

    # Check that certifications are rendered correctly
    assert "AWS Certified Developer - Associate (2023)" in rendered


def test_render_template_with_skills() -> None:
    """Test rendering a template with skills data."""
    # Test data with skills
    data = {
        "name": "Test User",
        "contact": {
            "phone": "555-123-4567",
            "email": "test@example.com",
            "linkedin": "testuser",
            "github": "testuser",
        },
        "education": [],
        "experience": [],
        "projects": [],
        "skills": [
            {
                "category": "Languages",
                "list": ["Python", "JavaScript", "Java"],
            },
            {
                "category": "Frameworks",
                "list": ["React", "Django", "Spring"],
            },
        ],
    }

    # Render the template
    rendered = render_template(data)

    # Check that the skills data is correctly inserted
    assert "Languages" in rendered
    assert "Python, JavaScript, Java" in rendered
    assert "Frameworks" in rendered
    assert "React, Django, Spring" in rendered


def test_render_template_with_optimization_params() -> None:
    """Test rendering a template with optimization parameters."""
    # Test data
    data = {
        "name": "Test User",
        "contact": {
            "phone": "555-123-4567",
            "email": "test@example.com",
            "linkedin": "testuser",
            "github": "testuser",
        },
        "education": [],
        "experience": [],
        "projects": [],
        "skills": [],
    }

    # Test with font optimization enabled
    optimization_params = {
        "font_size": "10pt",
        "margin_reduction": 0.1,
        "spacing_factor": 0.8,
        "use_cormorant_font": True,
    }

    # Render the template with optimization
    rendered = render_template(data, optimization_params=optimization_params)

    # Check that optimization parameters are applied
    assert "\\documentclass[letterpaper,10pt]{article}" in rendered
    assert "\\usepackage{CormorantGaramond}" in rendered
    assert "% \\usepackage{CormorantGaramond}" not in rendered

    # Test with font optimization disabled
    optimization_params_no_font = {
        "font_size": "11pt",
        "margin_reduction": 0,
        "spacing_factor": 1.0,
        "use_cormorant_font": False,
    }

    # Render the template without font optimization
    rendered_no_font = render_template(data, optimization_params=optimization_params_no_font)

    # Check that font is not enabled
    assert "\\documentclass[letterpaper,11pt]{article}" in rendered_no_font
    assert "% \\usepackage{CormorantGaramond}" in rendered_no_font
    assert "\\usepackage{CormorantGaramond}" not in rendered_no_font.replace(
        "% \\usepackage{CormorantGaramond}", ""
    )


def test_render_template_with_missing_fields() -> None:
    """Test rendering a template with missing fields."""
    # Test data with missing fields
    data: dict = {}  # Empty data

    # Render the template should raise KeyError
    with pytest.raises(KeyError):
        render_template(data)


def test_render_template_with_nonexistent_template() -> None:
    """Test rendering with a non-existent template."""
    # Test data
    data = {
        "name": "Test User",
        "contact": {
            "phone": "555-123-4567",
            "email": "test@example.com",
            "linkedin": "testuser",
            "github": "testuser",
        },
        "education": [],
        "experience": [],
        "projects": [],
        "skills": [],
    }

    # Render the template
    # This should work because the function uses the built-in resume.tex.template
    rendered = render_template(data)

    # Check that the data is correctly inserted
    assert "Test User" in rendered
    assert "555-123-4567" in rendered
    assert "test@example.com" in rendered
    assert "testuser" in rendered


def _minimal_data() -> dict:
    """
    Build the smallest valid resume data used by the tests below.
    """
    return {
        "name": "Test User",
        "contact": {"email": "test@example.com"},
        "education": [],
        "experience": [],
        "projects": [],
        "skills": [],
    }


def test_contact_line_omits_missing_fields() -> None:
    """
    Contact fields that are absent should not appear in the header.
    """
    rendered = render_template(_minimal_data())

    assert "mailto:test@example.com" in rendered
    assert "linkedin.com/in/" not in rendered
    assert "github.com/" not in rendered


def test_contact_line_includes_website() -> None:
    """
    A website should render as a link between LinkedIn and GitHub.
    """
    data = _minimal_data()
    data["contact"].update({"linkedin": "testuser", "website": "example.com", "github": "gh"})

    rendered = render_template(data)

    assert r"\href{https://example.com}{\underline{example.com}}" in rendered
    assert (
        rendered.index("linkedin.com/in/testuser")
        < rendered.index("https://example.com")
        < rendered.index("github.com/gh")
    )


def test_education_gpa() -> None:
    """
    GPA should follow the degree.
    """
    data = _minimal_data()
    data["education"] = [
        {
            "school": "Uni",
            "location": "City",
            "degree": "BS in CS",
            "dates": "2023 - 2027",
            "gpa": "3.5/4.0",
        }
    ]

    rendered = render_template(data)

    assert "BS in CS, GPA: 3.5/4.0" in rendered


def test_achievement_emphasis() -> None:
    """
    A *span* in an achievement string should render in italics.
    """
    data = _minimal_data()
    data["achievements"] = ["Placed first in the *\u201cOpen Cup\u201d* contest."]

    rendered = render_template(data)

    assert "\\emph{\u201cOpen Cup\u201d}" in rendered
