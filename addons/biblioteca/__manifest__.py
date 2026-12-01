{
    'name': 'Biblioteca',
    'version': '1.0',
    'summary': 'Modulo del curso: modelos, vistas, seguridad y web publica',
    'license': 'LGPL-3',
    'depends': ['base', 'web', 'mail'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/biblioteca_libro_views.xml',
        'views/biblioteca_socio_views.xml',
        'views/biblioteca_prestamo_views.xml',
        'wizard/devolver_wizard_views.xml',
        'views/biblioteca_templates.xml',
        'report/prestamo_report.xml',
        
    ],
    'assets': {
        'web.assets_frontend': [
            'biblioteca/static/src/scss/biblioteca.scss',
        ],
    },
    'installable': True,
    'application': True,
}
