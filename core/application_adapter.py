def get_company(application):

    return application.get(
        "company",
        "-"
    )


def get_position(application):

    return application.get(
        "position",
        "-"
    )



def get_status(application):

    return application.get(
        "status",
        "-"
    )



def get_resume_path(application):

    """
    获取当前简历路径
    """

    resume = application.get(
        "resume",
        {}
    )


    if isinstance(
        resume,
        str
    ):
        # 兼容旧数据
        return resume


    return resume.get(
        "current",
        "-"
    )



def get_resume_versions(application):

    resume = application.get(
        "resume",
        {}
    )


    if isinstance(
        resume,
        dict
    ):
        return resume.get(
            "versions",
            []
        )


    return []



def get_critic_score(application):

    critic = application.get(
        "critic",
        {}
    )


    if isinstance(
        critic,
        dict
    ):
        return critic.get(
            "score",
            "-"
        )


    # 兼容旧数据
    return application.get(
        "critic_score",
        "-"
    )



def get_critic_report(application):

    critic = application.get(
        "critic",
        {}
    )


    if isinstance(
        critic,
        dict
    ):
        return critic.get(
            "report",
            ""
        )


    return ""



def get_keywords(application):

    jd = application.get(
        "jd",
        {}
    )


    return jd.get(
        "keywords",
        []
    )



def get_jd_profile(application):

    jd = application.get(
        "jd",
        {}
    )


    return jd.get(
        "profile",
        {}
    )