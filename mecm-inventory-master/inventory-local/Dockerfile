ARG MAVEN_IMAGE=maven:3.8.8-eclipse-temurin-8
ARG JAVA_IMAGE=eclipse-temurin:8-jre
FROM ${MAVEN_IMAGE} AS build
ARG MODULE
WORKDIR /build
COPY inventory-local/dependencies/eg-parent-pom.xml /build/parent.xml
RUN --mount=type=cache,target=/root/.m2 mvn -B -ntp -f /build/parent.xml install -N -DskipTests
COPY ${MODULE}/pom.xml /build/pom.xml
COPY ${MODULE}/src/ /build/src/
RUN --mount=type=cache,target=/root/.m2 mvn -B -ntp package -DskipTests -Dcheckstyle.skip -Dfindbugs.skip -Dspotbugs.skip && \
    find /build/target -maxdepth 1 -name '*.jar' ! -name '*.original' -print -quit | xargs -r -I '{}' cp '{}' /build/app.jar && test -s /build/app.jar
FROM ${JAVA_IMAGE}
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/* && \
    groupadd -g 166 eguser && useradd -u 166 -g 166 -M -s /usr/sbin/nologin eguser && \
    mkdir -p /opt/edgegallery /usr/mecm-north/file /home/mecm-inventory && \
    chown -R eguser:eguser /opt/edgegallery /usr/mecm-north /home/mecm-inventory
COPY --from=build /build/app.jar /opt/edgegallery/app.jar
USER eguser
WORKDIR /opt/edgegallery
ENTRYPOINT ["java","-jar","/opt/edgegallery/app.jar"]
