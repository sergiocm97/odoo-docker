ARG ODOO_BASE_IMAGE=odoo:19.0
FROM ${ODOO_BASE_IMAGE}

ARG CLICK_ODOO_CONTRIB_VERSION=1.24

USER root

RUN python3 -m pip install \
    --no-cache-dir \
    --break-system-packages \
    "click-odoo-contrib==${CLICK_ODOO_CONTRIB_VERSION}"

COPY --chmod=0755 docker/odoo-secure-entrypoint.sh /usr/local/bin/odoo-secure-entrypoint

USER odoo

ENTRYPOINT ["/usr/local/bin/odoo-secure-entrypoint"]
CMD ["odoo"]
