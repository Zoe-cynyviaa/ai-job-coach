import os
import json
from datetime import datetime


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

APPLICATION_FILE = os.path.join(
    BASE_DIR,
    "database",
    "applications.json"
)


def load_applications():

    if not os.path.exists(
        APPLICATION_FILE
    ):
        return []

    try:

        with open(
            APPLICATION_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except (
        json.JSONDecodeError,
        OSError
    ):

        return []


def save_applications(data):

    os.makedirs(
        os.path.dirname(
            APPLICATION_FILE
        ),
        exist_ok=True
    )

    with open(
        APPLICATION_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )


def update_application_metadata(
    application_id,
    metadata
):

    applications = load_applications()

    for item in applications:

        if str(
            item.get("id")
        ) == str(
            application_id
        ):

            item.update(
                metadata
            )

            break

    save_applications(
        applications
    )


def find_application_by_source_hash(
    source_hash
):

    applications = load_applications()

    for item in applications:

        if (
            source_hash
            and
            item.get(
                "source_hash"
            ) == source_hash
        ):

            return item

    return None


def add_application(
    job_profile,
    resume_path=None,
    critic_score=None,
    jd_image=None,
    critic_report=None
):

    applications = load_applications()

    now = datetime.now()

    application = {

        "id":
            now.strftime(
                "%Y%m%d%H%M%S"
            ),

        "company":
            job_profile.get(
                "company",
                ""
            ),

        "position":
            job_profile.get(
                "position",
                ""
            ),

        "jd": {

            "profile":
                job_profile,

            "keywords":
                job_profile.get(
                    "ats_keywords",
                    []
                )

        },

        "resume": {

            "current":
                resume_path,

            "versions": [

                {
                    "version":
                        "v1",

                    "path":
                        resume_path,

                    "created":
                        now.strftime(
                            "%Y-%m-%d"
                        )
                }

            ]

        },

        "critic": {

            "score":
                critic_score,

            "report":
                critic_report

        },

        "status":
            "待投递",

        "timeline": {

            "created":
                now.strftime(
                    "%Y-%m-%d"
                ),

            "updated":
                now.strftime(
                    "%Y-%m-%d"
                )

        },

        "interviews":
            [],

        "notes":
            "",

        "jd_image":
            jd_image

    }

    applications.append(
        application
    )

    save_applications(
        applications
    )

    return application