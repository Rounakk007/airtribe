package com.airtribe.taskmaster.repository;

import com.airtribe.taskmaster.entity.TaskAssignment;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface TaskAssignmentRepository extends JpaRepository<TaskAssignment, Long> {
    List<TaskAssignment> findByAssigneeId(Long assigneeId);
    Optional<TaskAssignment> findByTaskIdAndAssigneeId(Long taskId, Long assigneeId);
    boolean existsByTaskIdAndAssigneeId(Long taskId, Long assigneeId);
    void deleteByTaskIdAndAssigneeId(Long taskId, Long assigneeId);
}
