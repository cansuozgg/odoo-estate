{
    'name': 'Real Estate',
    'version': '18.0.1.0.0',
    'summary': 'Manage properties, property types and purchase offers',
    'category': 'Real Estate',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/estate_property_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_menus.xml',
    ],
    'demo': [
        'demo/estate_demo.xml',
    ],
    'installable': True,
    'application': True,
}
