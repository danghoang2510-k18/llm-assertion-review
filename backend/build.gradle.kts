plugins {
    java
    id("org.springframework.boot") version "3.5.10"
    id("io.spring.dependency-management") version "1.1.7"
    id("info.solidsoft.pitest") version "1.15.0"
}

group = "com.lekhoi"
version = "0.0.1-SNAPSHOT"
description = "Smart Warehouse Management System"

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(23)
    }
}

repositories {
    mavenCentral()
}

dependencies {
    implementation("org.springframework.boot:spring-boot-starter-web")
    implementation("org.springframework.boot:spring-boot-starter-data-jpa")
    implementation("org.springframework.boot:spring-boot-starter-validation")
    runtimeOnly("com.mysql:mysql-connector-j")

    implementation("org.springframework.boot:spring-boot-starter-security")
    implementation("org.springframework.boot:spring-boot-starter-oauth2-resource-server")

    compileOnly("org.projectlombok:lombok")
    annotationProcessor("org.projectlombok:lombok")
    testCompileOnly("org.projectlombok:lombok")
    testAnnotationProcessor("org.projectlombok:lombok")

    implementation("org.mapstruct:mapstruct:1.5.5.Final")
    implementation("com.github.librepdf:openpdf:2.0.3")
    annotationProcessor("org.mapstruct:mapstruct-processor:1.5.5.Final")
    annotationProcessor("org.projectlombok:lombok-mapstruct-binding:0.2.0")

    testImplementation("org.springframework.boot:spring-boot-starter-test")
    testImplementation("org.springframework.security:spring-security-test")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.withType<Test> {
    useJUnitPlatform()
}

// Which version of the two test classes to use: -Pdataset=original (default) or -Pdataset=edited.
val datasetVariant = (findProperty("dataset") as String?) ?: "original"
require(datasetVariant in listOf("original", "edited")) { "-Pdataset must be 'original' or 'edited'" }
layout.buildDirectory.set(file("build/$datasetVariant"))

sourceSets {
    test {
        java.setSrcDirs(listOf(file("../dataset/tests-$datasetVariant")))
    }
}

pitest {
    // Run PITest on the project toolchain (Java 23) even when Gradle itself runs on another JDK.
    jvmPath.set(javaToolchains.launcherFor(java.toolchain).map { it.executablePath })
    pitestVersion.set("1.30.2")
    junit5PluginVersion.set("1.2.3")
    targetClasses.set(listOf(
        "com.lekhoi.smart_warehouse.service.StockDocumentService",
        "com.lekhoi.smart_warehouse.service.StocktakeService"
    ))
    targetTests.set(listOf(
        "com.lekhoi.smart_warehouse.service.StockDocumentServiceTest*",
        "com.lekhoi.smart_warehouse.service.StocktakeServiceTest*"
    ))
    mutators.set(listOf("ALL"))
    fullMutationMatrix.set(true)
    reportDir.set(layout.buildDirectory.dir("reports/pitest"))
    outputFormats.set(listOf("XML", "HTML"))
    timestampedReports.set(false)
    threads.set((findProperty("pitThreads") as String?)?.toInt() ?: 4)
}
