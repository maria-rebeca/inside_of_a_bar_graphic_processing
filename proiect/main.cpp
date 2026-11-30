	//
//  main.cpp  -  Proiect PG: interiorul unui bar
//  Pornit de la scheletul din Laboratorul 8.
//
//  FAZA 0 - baza proiectului:
//    * camera FPS: W/A/S/D + mouse                  (Lab 5 - tema 3)
//    * miscare independenta de FPS (deltaTime)      (Lab 6 - sectiunea 3.3)
//    * transformari pe scena: rotatie/scalare/translatie pe taste (Lab 5)
//    * moduri de afisare: solid / wireframe / puncte (Lab 3 - tema 3)
//    * redimensionarea ferestrei
//

#if defined (__APPLE__)
	#define GLFW_INCLUDE_GLCOREARB
	#define GL_SILENCE_DEPRECATION
#else
	#define GLEW_STATIC
	#include <GL/glew.h>
#endif

#include <GLFW/glfw3.h>

#include <glm/glm.hpp>
#include <glm/gtc/matrix_transform.hpp>
#include <glm/gtc/matrix_inverse.hpp>
#include <glm/gtc/type_ptr.hpp>

#include "Shader.hpp"
#include "Model3D.hpp"
#include "Camera.hpp"

#include <iostream>

// =====================================================================
// FEREASTRA
// =====================================================================
int glWindowWidth = 1280;
int glWindowHeight = 720;
int retina_width, retina_height;
GLFWwindow* glWindow = NULL;

// =====================================================================
// MATRICI SI LOCATIILE UNIFORM-URILOR   (Lab 3 - uniform, Lab 5 - matrici)
// =====================================================================
glm::mat4 model;
glm::mat4 view;
glm::mat4 projection;
glm::mat3 normalMatrix;

GLint modelLoc;
GLint viewLoc;
GLint projectionLoc;
GLint normalMatrixLoc;

// lumina directionala (Lab 7) - va deveni "lumina de la fereastra"
glm::vec3 lightDir;
glm::vec3 lightColor;
GLint lightDirLoc;
GLint lightColorLoc;

// =====================================================================
// CAMERA   (Lab 5)
// Unitatea de masura a scenei: 1 unitate = 1 metru.
// Camera porneste la inaltimea ochilor (1.7 m), la 5 m de origine, privind spre -Z.
// =====================================================================
gps::Camera myCamera(
	glm::vec3(0.0f, 1.7f, 5.0f),
	glm::vec3(0.0f, 1.7f, 0.0f),
	glm::vec3(0.0f, 1.0f, 0.0f));

float cameraSpeed = 1.0f;        // metri pe SECUNDA (nu pe cadru!)
float mouseSensitivity = 0.01f;   // grade per pixel miscat
float yaw = -90.0f;              // -90 = privim spre -Z (consistent cu tinta de mai sus)
float pitch = 0.0f;
bool firstMouse = true;
double lastMouseX = 0.0, lastMouseY = 0.0;
bool mouseCaptured = true;       // tasta M elibereaza / captureaza cursorul

// =====================================================================
// TIMP   (Lab 6 - animatie independenta de numarul de cadre pe secunda)
// =====================================================================
float deltaTime = 0.0f;          // secunde trecute de la cadrul anterior
double lastFrameTime = 0.0;

// =====================================================================
// INPUT
// =====================================================================
bool pressedKeys[1024];

// =====================================================================
// TRANSFORMARI ALE SCENEI (cerinta: scalare, translatie, rotatie)   (Lab 5)
//   Q / E        - rotire in jurul axei Y
//   Z / X        - micsorare / marire
//   sageti       - translatie pe X si Z
// =====================================================================
float sceneAngleY = 0.0f;
float sceneScale = 1.0f;
glm::vec3 sceneOffset(0.0f);

// =====================================================================
// OBIECTE SI SHADERE   (Lab 6 - Model3D, Lab 3/5 - gps::Shader)
// =====================================================================
gps::Model3D testModel;          // model temporar, pana punem barul
gps::Shader myCustomShader;

// ---------------------------------------------------------------------
GLenum glCheckError_(const char *file, int line) {
	GLenum errorCode;
	while ((errorCode = glGetError()) != GL_NO_ERROR)
	{
		std::string error;
		switch (errorCode)
		{
		case GL_INVALID_ENUM:                  error = "INVALID_ENUM"; break;
		case GL_INVALID_VALUE:                 error = "INVALID_VALUE"; break;
		case GL_INVALID_OPERATION:             error = "INVALID_OPERATION"; break;
		case GL_OUT_OF_MEMORY:                 error = "OUT_OF_MEMORY"; break;
		case GL_INVALID_FRAMEBUFFER_OPERATION: error = "INVALID_FRAMEBUFFER_OPERATION"; break;
		}
		std::cout << error << " | " << file << " (" << line << ")" << std::endl;
	}
	return errorCode;
}
#define glCheckError() glCheckError_(__FILE__, __LINE__)

// =====================================================================
// CALLBACK-URI
// =====================================================================

// Fereastra a fost redimensionata: refacem viewport-ul si matricea de proiectie,
// altfel imaginea se deformeaza (raportul de aspect s-a schimbat - Lab 5, 3.3.2).
void windowResizeCallback(GLFWwindow* window, int width, int height) {
	glfwGetFramebufferSize(window, &retina_width, &retina_height);
	if (retina_width == 0 || retina_height == 0) return;   // fereastra minimizata

	glViewport(0, 0, retina_width, retina_height);

	projection = glm::perspective(glm::radians(55.0f),
		(float)retina_width / (float)retina_height, 0.1f, 200.0f);
	myCustomShader.useShaderProgram();
	glUniformMatrix4fv(projectionLoc, 1, GL_FALSE, glm::value_ptr(projection));
}

// Tastatura. Doua feluri de taste:
//  - taste "tinute apasate" (miscare): le memoram in pressedKeys[] si le citim in processMovement()
//  - taste "o singura apasare" (comutatoare): le tratam AICI, doar la GLFW_PRESS,
//    ca sa nu se comute de 60 de ori pe secunda cat timp tii tasta.
void keyboardCallback(GLFWwindow* window, int key, int scancode, int action, int mode) {
	if (key == GLFW_KEY_ESCAPE && action == GLFW_PRESS)
		glfwSetWindowShouldClose(window, GL_TRUE);

	if (key >= 0 && key < 1024) {
		if (action == GLFW_PRESS)
			pressedKeys[key] = true;
		else if (action == GLFW_RELEASE)
			pressedKeys[key] = false;
	}

	if (action != GLFW_PRESS) return;

	// Moduri de afisare (Lab 3 - tema 3: glPolygonMode)
	switch (key) {
	case GLFW_KEY_1: glPolygonMode(GL_FRONT_AND_BACK, GL_FILL);  break;  // solid
	case GLFW_KEY_2: glPolygonMode(GL_FRONT_AND_BACK, GL_LINE);  break;  // wireframe
	case GLFW_KEY_3: glPolygonMode(GL_FRONT_AND_BACK, GL_POINT); break;  // doar varfurile
	case GLFW_KEY_M:
		// elibereaza / captureaza mouse-ul (util cand vrei sa iesi din fereastra)
		mouseCaptured = !mouseCaptured;
		glfwSetInputMode(window, GLFW_CURSOR, mouseCaptured ? GLFW_CURSOR_DISABLED : GLFW_CURSOR_NORMAL);
		firstMouse = true;
		break;
	}
}

// Mouse-ul roteste camera (Lab 5 - tema 3).
// GLFW ne da pozitia cursorului in PIXELI; ne intereseaza doar cat s-a miscat fata de data trecuta.
void mouseCallback(GLFWwindow* window, double xpos, double ypos) {
	if (!mouseCaptured) return;

	if (firstMouse) {             // prima citire: nu avem "pozitia anterioara", deci n-o luam in calcul
		lastMouseX = xpos;
		lastMouseY = ypos;
		firstMouse = false;
		return;
	}

	float xOffset = (float)(xpos - lastMouseX) * mouseSensitivity;
	// In pixeli, y creste IN JOS; noi vrem "mouse in sus = privesc in sus", deci inversam semnul.
	float yOffset = (float)(lastMouseY - ypos) * mouseSensitivity;
	lastMouseX = xpos;
	lastMouseY = ypos;

	yaw += xOffset;
	pitch += yOffset;

	// nu lasam camera sa se dea "peste cap" (la 90 de grade, FRONT devine paralel cu UP)
	if (pitch > 89.0f)  pitch = 89.0f;
	if (pitch < -89.0f) pitch = -89.0f;

	myCamera.rotate(pitch, yaw);
}

// Tastele tinute apasate. Totul se inmulteste cu deltaTime,
// deci viteza e aceeasi indiferent cate cadre pe secunda are calculatorul (Lab 6, 3.3).
void processMovement() {
	float step = cameraSpeed * deltaTime;

	if (pressedKeys[GLFW_KEY_W]) myCamera.move(gps::MOVE_FORWARD, step);
	if (pressedKeys[GLFW_KEY_S]) myCamera.move(gps::MOVE_BACKWARD, step);
	if (pressedKeys[GLFW_KEY_A]) myCamera.move(gps::MOVE_LEFT, step);
	if (pressedKeys[GLFW_KEY_D]) myCamera.move(gps::MOVE_RIGHT, step);

	// transformari ale scenei
	if (pressedKeys[GLFW_KEY_Q]) sceneAngleY -= 60.0f * deltaTime;   // 60 grade / secunda
	if (pressedKeys[GLFW_KEY_E]) sceneAngleY += 60.0f * deltaTime;
	if (pressedKeys[GLFW_KEY_Z]) sceneScale = glm::max(0.1f, sceneScale - 0.5f * deltaTime);
	if (pressedKeys[GLFW_KEY_X]) sceneScale += 0.5f * deltaTime;
	if (pressedKeys[GLFW_KEY_LEFT])  sceneOffset.x -= 2.0f * deltaTime;
	if (pressedKeys[GLFW_KEY_RIGHT]) sceneOffset.x += 2.0f * deltaTime;
	if (pressedKeys[GLFW_KEY_UP])    sceneOffset.z -= 2.0f * deltaTime;
	if (pressedKeys[GLFW_KEY_DOWN])  sceneOffset.z += 2.0f * deltaTime;
}

// =====================================================================
// INITIALIZARI
// =====================================================================
bool initOpenGLWindow() {
	if (!glfwInit()) {
		fprintf(stderr, "ERROR: could not start GLFW3\n");
		return false;
	}

	glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 4);
	glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 1);
	glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, GL_TRUE);
	glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE);

	glfwWindowHint(GLFW_SCALE_TO_MONITOR, GLFW_TRUE);  // ferestre HiDPI
	glfwWindowHint(GLFW_SRGB_CAPABLE, GLFW_TRUE);      // framebuffer sRGB (vezi initOpenGLState)
	glfwWindowHint(GLFW_SAMPLES, 4);                   // antialiasing

	glWindow = glfwCreateWindow(glWindowWidth, glWindowHeight, "Bar - Proiect PG", NULL, NULL);
	if (!glWindow) {
		fprintf(stderr, "ERROR: could not open window with GLFW3\n");
		glfwTerminate();
		return false;
	}

	glfwSetWindowSizeCallback(glWindow, windowResizeCallback);
	glfwSetKeyCallback(glWindow, keyboardCallback);
	glfwSetCursorPosCallback(glWindow, mouseCallback);
	glfwSetInputMode(glWindow, GLFW_CURSOR, GLFW_CURSOR_DISABLED);  // cursor ascuns, pentru camera FPS

	glfwMakeContextCurrent(glWindow);
	glfwSwapInterval(1);

#if not defined (__APPLE__)
	glewExperimental = GL_TRUE;
	glewInit();
#endif

	printf("Renderer: %s\n", glGetString(GL_RENDERER));
	printf("OpenGL version supported %s\n", glGetString(GL_VERSION));

	glfwGetFramebufferSize(glWindow, &retina_width, &retina_height);
	return true;
}

void initOpenGLState() {
	glClearColor(0.05f, 0.05f, 0.07f, 1.0f);  // aproape negru: suntem intr-un bar
	glViewport(0, 0, retina_width, retina_height);

	glEnable(GL_DEPTH_TEST);   // ce e in fata acopera ce e in spate
	glDepthFunc(GL_LESS);
	glEnable(GL_CULL_FACE);    // nu desena fetele vazute din spate (vezi Farmhouse fara pereti!)
	glCullFace(GL_BACK);
	glFrontFace(GL_CCW);

	glPointSize(3.0f);         // marimea punctelor in modul "3" (GL_POINT)

	// Texturile se incarca in Model3D cu GL_SRGB; framebuffer-ul sRGB face conversia
	// inapoi la afisare, deci culorile ies corecte (spre deosebire de proiectul din lab 6).
	glEnable(GL_FRAMEBUFFER_SRGB);
}

void initObjects() {
	// MODEL TEMPORAR - doar ca sa avem ceva de testat camera si luminile.
	testModel.LoadModel("objects/nanosuit/nanosuit.obj", "objects/nanosuit/");
}

void initShaders() {
	myCustomShader.loadShader("shaders/shaderStart.vert", "shaders/shaderStart.frag");
}

// Aflam O SINGURA DATA locatiile uniform-urilor si trimitem valorile care nu se schimba.
void initUniforms() {
	myCustomShader.useShaderProgram();

	modelLoc        = glGetUniformLocation(myCustomShader.shaderProgram, "model");
	viewLoc         = glGetUniformLocation(myCustomShader.shaderProgram, "view");
	projectionLoc   = glGetUniformLocation(myCustomShader.shaderProgram, "projection");
	normalMatrixLoc = glGetUniformLocation(myCustomShader.shaderProgram, "normalMatrix");
	lightDirLoc     = glGetUniformLocation(myCustomShader.shaderProgram, "lightDir");
	lightColorLoc   = glGetUniformLocation(myCustomShader.shaderProgram, "lightColor");

	// proiectia: fov 55 grade, aspect = latime/inaltime, near 0.1 m, far 200 m (Lab 5, 3.3.2)
	projection = glm::perspective(glm::radians(55.0f),
		(float)retina_width / (float)retina_height, 0.1f, 200.0f);
	glUniformMatrix4fv(projectionLoc, 1, GL_FALSE, glm::value_ptr(projection));

	// directia SPRE lumina, in coordonatele lumii (Lab 7)
	lightDir = glm::vec3(0.0f, 1.0f, 1.0f);
	lightColor = glm::vec3(1.0f, 1.0f, 1.0f);   // lumina alba
	glUniform3fv(lightColorLoc, 1, glm::value_ptr(lightColor));
}

// =====================================================================
// DESENARE
// =====================================================================

// Deseneaza un model cu o matrice model data.
// Matricea normala depinde de model SI de view, deci se recalculeaza pentru fiecare obiect (Lab 7, 3.3).
void drawObject(gps::Model3D& object, const glm::mat4& modelMatrix, gps::Shader& shader) {
	glUniformMatrix4fv(modelLoc, 1, GL_FALSE, glm::value_ptr(modelMatrix));

	normalMatrix = glm::mat3(glm::inverseTranspose(view * modelMatrix));
	glUniformMatrix3fv(normalMatrixLoc, 1, GL_FALSE, glm::value_ptr(normalMatrix));

	object.Draw(shader);
}

void renderScene() {
	glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);

	myCustomShader.useShaderProgram();

	// camera s-a putut misca -> trimitem matricea view la fiecare cadru
	view = myCamera.getViewMatrix();
	glUniformMatrix4fv(viewLoc, 1, GL_FALSE, glm::value_ptr(view));

	// calculele de lumina se fac in spatiul camerei (Lab 7), deci aducem si directia luminii acolo
	glm::vec3 lightDirEye = glm::inverseTranspose(glm::mat3(view)) * lightDir;
	glUniform3fv(lightDirLoc, 1, glm::value_ptr(lightDirEye));

	// transformarea "globala" a scenei, controlata din taste.
	// Ordinea se citeste de la DREAPTA la STANGA (Lab 5): intai scalare, apoi rotatie, apoi translatie.
	glm::mat4 sceneMatrix = glm::translate(glm::mat4(1.0f), sceneOffset);
	sceneMatrix = glm::rotate(sceneMatrix, glm::radians(sceneAngleY), glm::vec3(0.0f, 1.0f, 0.0f));
	sceneMatrix = glm::scale(sceneMatrix, glm::vec3(sceneScale));

	// --- obiectele scenei ---
	// nanosuit are ~15 unitati inaltime; il aducem la ~1.8 m (marimea unui om)
	glm::mat4 testModelMatrix = sceneMatrix * glm::scale(glm::mat4(1.0f), glm::vec3(0.12f));
	drawObject(testModel, testModelMatrix, myCustomShader);
}

void cleanup() {
	glfwDestroyWindow(glWindow);
	glfwTerminate();
}

// =====================================================================
// MAIN
// =====================================================================
int main(int argc, const char * argv[]) {

	if (!initOpenGLWindow()) {
		glfwTerminate();
		return 1;
	}

	initOpenGLState();
	initObjects();
	initShaders();
	initUniforms();
	myCamera.rotate(pitch, yaw);    // aliniem camera cu unghiurile initiale

	lastFrameTime = glfwGetTime();

	while (!glfwWindowShouldClose(glWindow)) {
		// cat timp a trecut de la cadrul anterior (Lab 6, 3.3)
		double now = glfwGetTime();
		deltaTime = (float)(now - lastFrameTime);
		lastFrameTime = now;

		processMovement();
		renderScene();

		glfwPollEvents();
		glfwSwapBuffers(glWindow);
	}

	cleanup();
	return 0;
}
