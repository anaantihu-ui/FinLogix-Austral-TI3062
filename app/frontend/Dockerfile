# syntax=docker/dockerfile:1
FROM nginx:stable-alpine
RUN rm -rf /usr/share/nginx/html/* /etc/nginx/conf.d/*
COPY index.html /usr/share/nginx/html/index.html
COPY <<'NGINX' /etc/nginx/nginx.conf
worker_processes auto;
pid /tmp/nginx.pid;
error_log /dev/stderr warn;
events { worker_connections 512; }
http {
    include /etc/nginx/mime.types;
    access_log /dev/stdout;
    server_tokens off;
    client_body_temp_path /tmp/body;
    proxy_temp_path /tmp/proxy;
    fastcgi_temp_path /tmp/fastcgi;
    uwsgi_temp_path /tmp/uwsgi;
    scgi_temp_path /tmp/scgi;
    server {
        listen 8080;
        root /usr/share/nginx/html;
        add_header X-Content-Type-Options nosniff always;
        add_header X-Frame-Options DENY always;
        add_header Referrer-Policy no-referrer always;
        add_header Content-Security-Policy "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'" always;
        location = / { limit_except GET { deny all; } try_files /index.html =404; }
        location / { return 404; }
    }
}
NGINX
USER 101:101
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=4s CMD wget -qO- http://127.0.0.1:8080/ || exit 1
ENTRYPOINT ["nginx","-g","daemon off;"]
