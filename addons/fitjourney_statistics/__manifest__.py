{
    "name": "FitJourney Statistics",
    "author": "Sergio Campos",
    "summary": "Personal progress dashboard for FitJourney",
    "version": "19.0.1.1.0",
    "category": "Productivity/Fitness",
    "license": "LGPL-3",
    "icon": "/fitjourney_statistics/static/description/icon-v16.png",
    "depends": ["fitjourney_core", "fitjourney_activity", "web"],
    "data": [
        "views/fitjourney_statistics_views.xml",
        "views/fitjourney_statistics_menus.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "fitjourney_statistics/static/src/progress_dashboard.js",
            "fitjourney_statistics/static/src/progress_dashboard.xml",
        ],
    },
    "application": False,
    "installable": True,
}
