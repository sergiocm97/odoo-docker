ARG ODOO_BASE_IMAGE=odoo:19.0
FROM ${ODOO_BASE_IMAGE}

COPY --chmod=0755 docker/odoo-secure-entrypoint.sh /usr/local/bin/odoo-secure-entrypoint

ENTRYPOINT ["/usr/local/bin/odoo-secure-entrypoint"]
CMD ["odoo"]
