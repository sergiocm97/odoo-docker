{
    "name": "FitJourney Core",
    "author": "Sergio Campos",
    "summary": "Core profiles, goals and wellness tracking for FitJourney",
    "version": "19.0.2.0.0",
    "category": "Productivity/Fitness",
    "license": "LGPL-3",
    "icon": "/fitjourney_core/static/description/icon-v16.png",
    "depends": ["base"],
    "data": [
        "security/fitjourney_security.xml",
        "security/ir.model.access.csv",
        "data/fitjourney_metric_type_data.xml",
        "views/fitjourney_profile_views.xml",
        "views/fitjourney_metric_type_views.xml",
        "views/fitjourney_metric_views.xml",
        "views/fitjourney_menus.xml",
    ],
    "application": False,
    "installable": True,
}

