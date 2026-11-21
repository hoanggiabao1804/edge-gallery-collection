FROM maven:3.8.8-eclipse-temurin-8 AS build
WORKDIR /build
COPY appo-local/dependencies/eg-parent-pom.xml /build/parent.xml
RUN --mount=type=cache,target=/root/.m2 mvn -B -ntp -f /build/parent.xml install -N -DskipTests
COPY pom.xml /build/pom.xml
COPY src/ /build/src/
RUN --mount=type=cache,target=/root/.m2 mvn -B -ntp package -DskipTests -Dcheckstyle.skip -Dfindbugs.skip -Dspotbugs.skip && \
    find /build/target -maxdepth 1 -name '*.jar' ! -name '*.original' -print -quit | xargs -r -I '{}' cp '{}' /build/app.jar && test -s /build/app.jar
FROM eclipse-temurin:8-jre
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/* && \
    groupadd -g 166 eguser && useradd -u 166 -g 166 -M -s /usr/sbin/nologin eguser && \
    mkdir -p /usr/app/packages && chown -R eguser:eguser /usr/app
COPY --from=build /build/app.jar /usr/app/app.jar
USER eguser
WORKDIR /usr/app
ENTRYPOINT ["java","-jar","/usr/app/app.jar"]
