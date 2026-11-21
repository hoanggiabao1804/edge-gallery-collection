ARG MAVEN_IMAGE=maven:3.8.8-eclipse-temurin-8
ARG JAVA_IMAGE=eclipse-temurin:8-jre

FROM ${MAVEN_IMAGE} AS build
WORKDIR /build
COPY user-mgmt-local/dependencies/eg-parent-pom.xml /build/eg-parent-pom.xml
RUN --mount=type=cache,target=/root/.m2 \
    mvn -B -ntp -f /build/eg-parent-pom.xml install -N -DskipTests
COPY pom.xml /build/pom.xml
RUN --mount=type=cache,target=/root/.m2 \
    mvn -B -ntp dependency:go-offline -DskipTests
COPY src/ /build/src/
RUN --mount=type=cache,target=/root/.m2 \
    mvn -B -ntp package -DskipTests -Dfindbugs.skip=true && \
    cp /build/target/user-mgmt-be.jar /build/app.jar

FROM ${JAVA_IMAGE}
RUN groupadd -g 166 eguser && useradd -u 166 -g 166 -M -s /usr/sbin/nologin eguser \
    && mkdir -p /opt/user-mgmt/keys /opt/user-mgmt/bootstrap \
    && chown -R eguser:eguser /opt/user-mgmt
WORKDIR /opt/user-mgmt
COPY --from=build /build/app.jar /opt/user-mgmt/app.jar
COPY user-mgmt-local/entrypoint.sh /opt/user-mgmt/entrypoint.sh
RUN chmod 755 /opt/user-mgmt/entrypoint.sh
USER eguser
EXPOSE 8067
ENTRYPOINT ["/opt/user-mgmt/entrypoint.sh"]
