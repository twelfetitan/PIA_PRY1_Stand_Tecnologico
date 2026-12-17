# ──────────────────────────────────────────────────────────────────
#  FeriaEstudiante Frontend — nginx Alpine
#  Imagen final ~23 MB, sin dependencias de Node ni build step
# ──────────────────────────────────────────────────────────────────
FROM nginx:alpine

# Eliminar la configuración por defecto de nginx
RUN rm /etc/nginx/conf.d/default.conf

# Copiar nuestra configuración personalizada
COPY nginx.conf /etc/nginx/nginx.conf

# Copiar los archivos estáticos al directorio raíz de nginx
COPY static/ /usr/share/nginx/html/

# Puerto expuesto
EXPOSE 80

# nginx arranca en primer plano por defecto en la imagen oficial
CMD ["nginx", "-g", "daemon off;"]
