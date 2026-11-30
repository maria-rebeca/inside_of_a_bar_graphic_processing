#include "Camera.hpp"

namespace gps {

    Camera::Camera(glm::vec3 cameraPosition, glm::vec3 cameraTarget, glm::vec3 cameraUp) {
        this->cameraPosition = cameraPosition;
        this->cameraTarget = cameraTarget;
        this->cameraUpDirection = cameraUp;

        this->cameraFrontDirection = glm::normalize(cameraTarget - cameraPosition);
        this->cameraRightDirection = glm::normalize(glm::cross(cameraFrontDirection, cameraUpDirection));
    }

    // lookAt(unde stau, unde ma uit, unde e sus)
    glm::mat4 Camera::getViewMatrix() {
        return glm::lookAt(cameraPosition, cameraPosition + cameraFrontDirection, cameraUpDirection);
    }

    void Camera::move(MOVE_DIRECTION direction, float speed) {
        switch (direction) {
        case MOVE_FORWARD:  cameraPosition += cameraFrontDirection * speed; break;
        case MOVE_BACKWARD: cameraPosition -= cameraFrontDirection * speed; break;
        case MOVE_RIGHT:    cameraPosition += cameraRightDirection * speed; break;
        case MOVE_LEFT:     cameraPosition -= cameraRightDirection * speed; break;
        }
        cameraTarget = cameraPosition + cameraFrontDirection;
    }

    // Rotire cu mouse-ul:
    // yaw = rotatia stanga-dreapta (in jurul axei Y)
    // pitch = rotatia sus-jos (in jurul axei X a camerei)
   void Camera::rotate(float pitch, float yaw) {
        glm::vec3 front;
        front.x = cos(glm::radians(yaw)) * cos(glm::radians(pitch));
        front.y = sin(glm::radians(pitch));
        front.z = sin(glm::radians(yaw)) * cos(glm::radians(pitch));

        cameraFrontDirection = glm::normalize(front);
        cameraRightDirection = glm::normalize(glm::cross(cameraFrontDirection, cameraUpDirection));
        cameraTarget = cameraPosition + cameraFrontDirection;
    }
}
