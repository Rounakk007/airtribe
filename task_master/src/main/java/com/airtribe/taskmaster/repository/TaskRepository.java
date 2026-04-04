package com.airtribe.taskmaster.repository;

import com.airtribe.taskmaster.entity.Task;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.stereotype.Repository;

@Repository
public interface TaskRepository extends JpaRepository<Task, Long>, JpaSpecificationExecutor<Task> {

    Page<Task> findByCreatedById(Long userId, Pageable pageable);

    Page<Task> findByTeamId(Long teamId, Pageable pageable);
}
