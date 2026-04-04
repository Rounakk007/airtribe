package com.airtribe.taskmaster.service;

import com.airtribe.taskmaster.dto.request.AssignTaskRequest;
import com.airtribe.taskmaster.dto.request.CreateTaskRequest;
import com.airtribe.taskmaster.dto.request.UpdateTaskRequest;
import com.airtribe.taskmaster.dto.request.UpdateTaskStatusRequest;
import com.airtribe.taskmaster.dto.response.TaskResponse;
import com.airtribe.taskmaster.dto.response.UserResponse;
import com.airtribe.taskmaster.entity.Task;
import com.airtribe.taskmaster.entity.TaskAssignment;
import com.airtribe.taskmaster.entity.Team;
import com.airtribe.taskmaster.entity.User;
import com.airtribe.taskmaster.enums.TaskPriority;
import com.airtribe.taskmaster.enums.TaskStatus;
import com.airtribe.taskmaster.exception.DuplicateResourceException;
import com.airtribe.taskmaster.exception.ResourceNotFoundException;
import com.airtribe.taskmaster.exception.UnauthorizedException;
import com.airtribe.taskmaster.repository.TaskAssignmentRepository;
import com.airtribe.taskmaster.repository.TaskRepository;
import com.airtribe.taskmaster.repository.TeamMemberRepository;
import com.airtribe.taskmaster.repository.TeamRepository;
import com.airtribe.taskmaster.repository.UserRepository;
import com.airtribe.taskmaster.util.AuthUtil;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;

@Service
@RequiredArgsConstructor
public class TaskService {

    private final TaskRepository taskRepository;
    private final TaskAssignmentRepository taskAssignmentRepository;
    private final TeamRepository teamRepository;
    private final TeamMemberRepository teamMemberRepository;
    private final UserRepository userRepository;
    private final AuthUtil authUtil;

    @Transactional
    public TaskResponse createTask(CreateTaskRequest request) {
        User currentUser = authUtil.getCurrentUser();

        Team team = null;
        if (request.getTeamId() != null) {
            team = teamRepository.findById(request.getTeamId())
                    .orElseThrow(() -> new ResourceNotFoundException("Team not found"));

            if (!teamMemberRepository.existsByTeamIdAndUserId(team.getId(), currentUser.getId())) {
                throw new UnauthorizedException("You are not a member of this team");
            }
        }

        Task task = Task.builder()
                .title(request.getTitle())
                .description(request.getDescription())
                .dueDate(request.getDueDate())
                .priority(request.getPriority() != null ? request.getPriority() : TaskPriority.MEDIUM)
                .status(TaskStatus.OPEN)
                .team(team)
                .createdBy(currentUser)
                .build();

        return mapToResponse(taskRepository.save(task));
    }

    public TaskResponse getTaskById(Long taskId) {
        return mapToResponse(getTaskOrThrow(taskId));
    }

    @Transactional
    public TaskResponse updateTask(Long taskId, UpdateTaskRequest request) {
        User currentUser = authUtil.getCurrentUser();
        Task task = getTaskOrThrow(taskId);
        checkTaskEditPermission(task, currentUser);

        if (request.getTitle() != null) task.setTitle(request.getTitle());
        if (request.getDescription() != null) task.setDescription(request.getDescription());
        if (request.getDueDate() != null) task.setDueDate(request.getDueDate());
        if (request.getPriority() != null) task.setPriority(request.getPriority());

        return mapToResponse(taskRepository.save(task));
    }

    @Transactional
    public void deleteTask(Long taskId) {
        User currentUser = authUtil.getCurrentUser();
        Task task = getTaskOrThrow(taskId);
        checkTaskEditPermission(task, currentUser);
        taskRepository.delete(task);
    }

    @Transactional
    public TaskResponse updateTaskStatus(Long taskId, UpdateTaskStatusRequest request) {
        User currentUser = authUtil.getCurrentUser();
        Task task = getTaskOrThrow(taskId);

        boolean isCreator = task.getCreatedBy().getId().equals(currentUser.getId());
        boolean isAssignee = taskAssignmentRepository.existsByTaskIdAndAssigneeId(taskId, currentUser.getId());

        if (!isCreator && !isAssignee) {
            throw new UnauthorizedException("Only the task creator or an assignee can update the status");
        }

        task.setStatus(request.getStatus());
        if (request.getStatus() == TaskStatus.COMPLETED) {
            task.setCompletedAt(LocalDateTime.now());
        } else {
            task.setCompletedAt(null);
        }

        return mapToResponse(taskRepository.save(task));
    }

    @Transactional
    public TaskResponse assignTask(Long taskId, AssignTaskRequest request) {
        User currentUser = authUtil.getCurrentUser();
        Task task = getTaskOrThrow(taskId);
        checkTaskEditPermission(task, currentUser);

        if (taskAssignmentRepository.existsByTaskIdAndAssigneeId(taskId, request.getAssigneeId())) {
            throw new DuplicateResourceException("User is already assigned to this task");
        }

        User assignee = userRepository.findById(request.getAssigneeId())
                .orElseThrow(() -> new ResourceNotFoundException("User not found"));

        TaskAssignment assignment = TaskAssignment.builder()
                .task(task)
                .assignee(assignee)
                .assignedBy(currentUser)
                .build();

        taskAssignmentRepository.save(assignment);
        return mapToResponse(taskRepository.findById(taskId).orElseThrow());
    }

    @Transactional
    public void unassignTask(Long taskId, Long userId) {
        User currentUser = authUtil.getCurrentUser();
        Task task = getTaskOrThrow(taskId);
        checkTaskEditPermission(task, currentUser);

        if (!taskAssignmentRepository.existsByTaskIdAndAssigneeId(taskId, userId)) {
            throw new ResourceNotFoundException("Assignment not found");
        }

        taskAssignmentRepository.deleteByTaskIdAndAssigneeId(taskId, userId);
    }

    public Page<TaskResponse> getAssignedTasks(TaskStatus status, TaskPriority priority,
                                                String query, LocalDateTime dueBefore,
                                                LocalDateTime dueAfter, Pageable pageable) {
        User currentUser = authUtil.getCurrentUser();

        Specification<Task> spec = Specification
                .where(TaskSpecification.hasAssignee(currentUser.getId()))
                .and(TaskSpecification.hasStatus(status))
                .and(TaskSpecification.hasPriority(priority))
                .and(TaskSpecification.titleOrDescriptionContains(query))
                .and(TaskSpecification.dueBefore(dueBefore))
                .and(TaskSpecification.dueAfter(dueAfter));

        return taskRepository.findAll(spec, pageable).map(this::mapToResponse);
    }

    public Page<TaskResponse> getCreatedTasks(TaskStatus status, TaskPriority priority,
                                               String query, LocalDateTime dueBefore,
                                               LocalDateTime dueAfter, Pageable pageable) {
        User currentUser = authUtil.getCurrentUser();

        Specification<Task> spec = Specification
                .where(TaskSpecification.hasCreator(currentUser.getId()))
                .and(TaskSpecification.hasStatus(status))
                .and(TaskSpecification.hasPriority(priority))
                .and(TaskSpecification.titleOrDescriptionContains(query))
                .and(TaskSpecification.dueBefore(dueBefore))
                .and(TaskSpecification.dueAfter(dueAfter));

        return taskRepository.findAll(spec, pageable).map(this::mapToResponse);
    }

    public Page<TaskResponse> getTeamTasks(Long teamId, TaskStatus status, TaskPriority priority,
                                            String query, LocalDateTime dueBefore,
                                            LocalDateTime dueAfter, Pageable pageable) {
        User currentUser = authUtil.getCurrentUser();

        if (!teamMemberRepository.existsByTeamIdAndUserId(teamId, currentUser.getId())) {
            throw new UnauthorizedException("You are not a member of this team");
        }

        Specification<Task> spec = Specification
                .where(TaskSpecification.hasTeam(teamId))
                .and(TaskSpecification.hasStatus(status))
                .and(TaskSpecification.hasPriority(priority))
                .and(TaskSpecification.titleOrDescriptionContains(query))
                .and(TaskSpecification.dueBefore(dueBefore))
                .and(TaskSpecification.dueAfter(dueAfter));

        return taskRepository.findAll(spec, pageable).map(this::mapToResponse);
    }

    private Task getTaskOrThrow(Long taskId) {
        return taskRepository.findById(taskId)
                .orElseThrow(() -> new ResourceNotFoundException("Task not found with id: " + taskId));
    }

    private void checkTaskEditPermission(Task task, User currentUser) {
        boolean isCreator = task.getCreatedBy().getId().equals(currentUser.getId());
        if (!isCreator && task.getTeam() != null) {
            boolean isAdminOrOwner = teamMemberRepository.existsByTeamIdAndUserIdAndRoleIn(
                    task.getTeam().getId(), currentUser.getId(),
                    List.of(com.airtribe.taskmaster.enums.TeamRole.OWNER,
                            com.airtribe.taskmaster.enums.TeamRole.ADMIN));
            if (!isAdminOrOwner) {
                throw new UnauthorizedException("You don't have permission to modify this task");
            }
        } else if (!isCreator) {
            throw new UnauthorizedException("You don't have permission to modify this task");
        }
    }

    private TaskResponse mapToResponse(Task task) {
        List<UserResponse> assignees = task.getAssignments().stream()
                .map(a -> UserResponse.builder()
                        .id(a.getAssignee().getId())
                        .name(a.getAssignee().getName())
                        .email(a.getAssignee().getEmail())
                        .build())
                .toList();

        return TaskResponse.builder()
                .id(task.getId())
                .title(task.getTitle())
                .description(task.getDescription())
                .status(task.getStatus())
                .priority(task.getPriority())
                .dueDate(task.getDueDate())
                .completedAt(task.getCompletedAt())
                .createdAt(task.getCreatedAt())
                .updatedAt(task.getUpdatedAt())
                .createdBy(UserResponse.builder()
                        .id(task.getCreatedBy().getId())
                        .name(task.getCreatedBy().getName())
                        .email(task.getCreatedBy().getEmail())
                        .build())
                .teamId(task.getTeam() != null ? task.getTeam().getId() : null)
                .teamName(task.getTeam() != null ? task.getTeam().getName() : null)
                .assignees(assignees)
                .build();
    }
}
