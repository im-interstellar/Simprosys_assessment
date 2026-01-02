# Simprosys_assessment

In file settings.py, change engine_url to the correct database connection string

In main.py, change the replace the jwt secret key with original secret key

For running the Application
    
    - $ docker build -t <image-name>:<version or last> .

    - $ docker run -d -p 80:80 -v${pwd}:/code <image-name>

    #to start, stop, or restart
    - $ docker start <container_id>
    - $ docker stop <container_id>
    - $ docker restart <container_id>