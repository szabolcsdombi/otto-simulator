FROM docker.io/library/python:3.14 AS game
RUN pip install --no-cache-dir pyodide-build
RUN pyodide xbuildenv install 314.0.3 && pyodide xbuildenv install-emscripten
COPY ottosim /ottosim
RUN pyodide build /ottosim -o /site --exports pyinit

FROM docker.io/library/python:3.14 AS build
WORKDIR /app
COPY app.py main.py ./
COPY shaders shaders
COPY data data
COPY --from=game /site /site
COPY index.html /site/
RUN python -m zipfile -c /site/app.zip app.py main.py shaders data && cd /site && ls *.whl > wheels.txt

FROM scratch AS site
COPY --from=build /site /

FROM docker.io/library/nginx
RUN sed -i 's/^worker_processes.*/worker_processes 2;/' /etc/nginx/nginx.conf
RUN sed -i 's|location / {|location / {\n        add_header Cache-Control no-cache;|' /etc/nginx/conf.d/default.conf
COPY --from=site / /usr/share/nginx/html

# podman build . -t otto-simulator && podman run --rm -p 8000:80 otto-simulator
