package com.airtribe.taskmaster.util;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.UUID;

@Component
public class FileStorageUtil {

    @Value("${app.upload.dir}")
    private String uploadDir;

    public String store(MultipartFile file, Long taskId) throws IOException {
        Path taskDir = Paths.get(uploadDir, String.valueOf(taskId));
        Files.createDirectories(taskDir);

        String uniqueFileName = UUID.randomUUID() + "_" + file.getOriginalFilename();
        Path destination = taskDir.resolve(uniqueFileName);
        Files.copy(file.getInputStream(), destination, StandardCopyOption.REPLACE_EXISTING);

        return destination.toString();
    }

    public void delete(String filePath) throws IOException {
        Path path = Paths.get(filePath);
        Files.deleteIfExists(path);
    }

    public Path resolvePath(String filePath) {
        return Paths.get(filePath);
    }
}
