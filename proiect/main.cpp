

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
#include <vector>
#include <algorithm>


int glWindowWidth = 1280;
int glWindowHeight = 720;
int retina_width, retina_height;
GLFWwindow* glWindow = NULL;


glm::mat4 model;
glm::mat4 view;
glm::mat4 projection;
glm::mat3 normalMatrix;

GLint modelLoc;
GLint viewLoc;
GLint projectionLoc;
GLint normalMatrixLoc;



glm::vec3 lightDir;
glm::vec3 lightColor;
GLint lightDirLoc;
GLint lightColorLoc;

// Lumina ambientala: minimul de lumina de peste tot
glm::vec3 ambientColor;
GLint ambientColorLoc;

// Becuri: lumini punctiforme - au pozitie si se sting cu distanta
struct PointLight {
	glm::vec3 position; // in coordonatele lumii (OpenGL)
	glm::vec3 color; // culoare * intensitate
	glm::vec3 attenuation;  // (Kc, Kl, Kq) - tabelul din laboratorul 8
};
std::vector<PointLight> pointLights;
const int MAX_POINT_LIGHTS = 16;

GLint numPointLightsLoc;
GLint pointLightPosEyeLoc;
GLint pointLightColorLoc;
GLint pointLightAttenLoc;



// Blender (x, y, z)  ->  OpenGL (x, z, -y)
gps::Camera myCamera(
	glm::vec3(8.0f, 1.7f, 7.0f),
	glm::vec3(8.0f, 1.7f, 0.0f),
	glm::vec3(0.0f, 1.0f, 0.0f));

float cameraSpeed = 2.5f; // metri pe secunda
float mouseSensitivity = 0.01f; // grade per pixel miscat
float yaw = -90.0f;
float pitch = 0.0f;
bool firstMouse = true;
double lastMouseX = 0.0, lastMouseY = 0.0;
bool mouseCaptured = true; // voi controla de la tasta M


float deltaTime = 0.0f; // secunde trecute de la cadrul anterior
double lastFrameTime = 0.0;


bool pressedKeys[1024];


float sceneAngleY = 0.0f;
float sceneScale = 1.0f;
glm::vec3 sceneOffset(0.0f);


gps::Model3D barModel;
gps::Shader myCustomShader;

// Manechinul de Mos Craciun (generat cu scripts/make_santa.py)
gps::Model3D santaModel;
const glm::vec3 santaPosition(4.7f, 0.0f, -0.5f);
const float santaAngle = 205.0f;

GLint specularStrengthLoc;

// Televizorul
gps::Model3D tvModel;        // carcasa + suportul
gps::Model3D tvScreenModel;  // ecranul + LED-ul de infrarosu
const glm::vec3 tvPosition(6.5f, 2.45f, -0.15f);
const float tvAngle = 180.0f;

// Semnul "Wet floor"
gps::Model3D wetSignModel;
const glm::vec3 wetSignPosition(5.3f, 0.0f, -0.5f);
const float wetSignAngle = 210.0f;

// cat de mult "lumineaza singur" obiectul desenat (0 = deloc, 1 = complet)
GLint emissiveLoc;

// Cele doua bai
gps::Model3D wcModel;
gps::Model3D wcGlowWomen, wcGlowMen;
gps::Model3D wcDoorWomen, wcDoorMen;


struct Door {
	gps::Model3D* model;
	glm::vec3 hinge;    // balamaua, in coordonate OpenGL
	glm::vec3 center;   // mijlocul golului de usa (pentru distanta pana la camera)
	float angle;        // unghiul curent de deschidere, in grade
};

Door doors[2] = {
	{ &wcDoorWomen, glm::vec3(11.06f, 0.0f, -13.0f), glm::vec3(11.5f, 0.0f, -13.0f), 0.0f },
	{ &wcDoorMen,   glm::vec3(14.06f, 0.0f, -13.0f), glm::vec3(14.5f, 0.0f, -13.0f), 0.0f },
};
const float DOOR_OPEN_ANGLE = 80.0f;   // cat de mult se deschide (grade)
const float DOOR_TRIGGER_DIST = 1.8f;  // de la ce distanta (metri) se deschide
const float DOOR_SPEED = 3.0f;         // cat de repede ajunge la unghiul dorit

// neonul din baia barbatilor palpaie: ii modificam lumina in fiecare cadru
int menLightIndex = -1;
glm::vec3 menLightBaseColor;
float menFlicker = 1.0f;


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



void windowResizeCallback(GLFWwindow* window, int width, int height) {
	glfwGetFramebufferSize(window, &retina_width, &retina_height);
	if (retina_width == 0 || retina_height == 0) return;

	glViewport(0, 0, retina_width, retina_height);

	projection = glm::perspective(glm::radians(55.0f),
		(float)retina_width / (float)retina_height, 0.1f, 200.0f);
	myCustomShader.useShaderProgram();
	glUniformMatrix4fv(projectionLoc, 1, GL_FALSE, glm::value_ptr(projection));
}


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

	
	switch (key) {
	case GLFW_KEY_1: glPolygonMode(GL_FRONT_AND_BACK, GL_FILL);  break;  // solid
	case GLFW_KEY_2: glPolygonMode(GL_FRONT_AND_BACK, GL_LINE);  break;  // wireframe
	case GLFW_KEY_3: glPolygonMode(GL_FRONT_AND_BACK, GL_POINT); break;  // doar varfurile
	case GLFW_KEY_M:
		mouseCaptured = !mouseCaptured;
		glfwSetInputMode(window, GLFW_CURSOR, mouseCaptured ? GLFW_CURSOR_DISABLED : GLFW_CURSOR_NORMAL);
		firstMouse = true;
		break;
	}
}


void mouseCallback(GLFWwindow* window, double xpos, double ypos) {
	if (!mouseCaptured) return;

	if (firstMouse) {
		lastMouseX = xpos;
		lastMouseY = ypos;
		firstMouse = false;
		return;
	}

	float xOffset = (float)(xpos - lastMouseX) * mouseSensitivity;
	float yOffset = (float)(lastMouseY - ypos) * mouseSensitivity;
	lastMouseX = xpos;
	lastMouseY = ypos;

	yaw += xOffset;
	pitch += yOffset;


	if (pitch > 89.0f)  pitch = 89.0f;
	if (pitch < -89.0f) pitch = -89.0f;

	myCamera.rotate(pitch, yaw);
}


void processMovement() {
	float step = cameraSpeed * deltaTime;
	if (pressedKeys[GLFW_KEY_LEFT_SHIFT]) step *= 3.0f; //

	if (pressedKeys[GLFW_KEY_W]) myCamera.move(gps::MOVE_FORWARD, step);
	if (pressedKeys[GLFW_KEY_S]) myCamera.move(gps::MOVE_BACKWARD, step);
	if (pressedKeys[GLFW_KEY_A]) myCamera.move(gps::MOVE_LEFT, step);
	if (pressedKeys[GLFW_KEY_D]) myCamera.move(gps::MOVE_RIGHT, step);


	if (pressedKeys[GLFW_KEY_Q]) sceneAngleY -= 60.0f * deltaTime;
	if (pressedKeys[GLFW_KEY_E]) sceneAngleY += 60.0f * deltaTime;
	if (pressedKeys[GLFW_KEY_Z]) sceneScale = glm::max(0.1f, sceneScale - 0.5f * deltaTime);
	if (pressedKeys[GLFW_KEY_X]) sceneScale += 0.5f * deltaTime;
	if (pressedKeys[GLFW_KEY_LEFT])  sceneOffset.x -= 2.0f * deltaTime;
	if (pressedKeys[GLFW_KEY_RIGHT]) sceneOffset.x += 2.0f * deltaTime;
	if (pressedKeys[GLFW_KEY_UP])    sceneOffset.z -= 2.0f * deltaTime;
	if (pressedKeys[GLFW_KEY_DOWN])  sceneOffset.z += 2.0f * deltaTime;
}


bool initOpenGLWindow() {
	if (!glfwInit()) {
		fprintf(stderr, "ERROR: could not start GLFW3\n");
		return false;
	}

	glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 4);
	glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 1);
	glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, GL_TRUE);
	glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE);

	glfwWindowHint(GLFW_SCALE_TO_MONITOR, GLFW_TRUE);
	glfwWindowHint(GLFW_SRGB_CAPABLE, GLFW_TRUE);
	glfwWindowHint(GLFW_SAMPLES, 4);

	glWindow = glfwCreateWindow(glWindowWidth, glWindowHeight, "Bar - Proiect PG", NULL, NULL);
	if (!glWindow) {
		fprintf(stderr, "ERROR: could not open window with GLFW3\n");
		glfwTerminate();
		return false;
	}

	glfwSetWindowSizeCallback(glWindow, windowResizeCallback);
	glfwSetKeyCallback(glWindow, keyboardCallback);
	glfwSetCursorPosCallback(glWindow, mouseCallback);
	glfwSetInputMode(glWindow, GLFW_CURSOR, GLFW_CURSOR_DISABLED);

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
	glClearColor(0.01f, 0.012f, 0.03f, 1.0f); // cer de noapte
	glViewport(0, 0, retina_width, retina_height);

	glEnable(GL_DEPTH_TEST);
	glDepthFunc(GL_LESS);
	glEnable(GL_CULL_FACE);
	glCullFace(GL_BACK);
	glFrontFace(GL_CCW);

	glPointSize(3.0f);

	
	glEnable(GL_FRAMEBUFFER_SRGB);
}

void initObjects() {
	barModel.LoadModel("objects/bar/bar.obj", "objects/bar/");

	santaModel.LoadModel("objects/santa/santa.obj", "objects/santa/");

	tvModel.LoadModel("objects/tv/tv.obj", "objects/tv/");
	tvScreenModel.LoadModel("objects/tv/tv_screen.obj", "objects/tv/");
	wetSignModel.LoadModel("objects/wet_sign/wet_sign.obj", "objects/wet_sign/");

	wcModel.LoadModel("objects/wc/wc.obj", "objects/wc/");
	wcGlowWomen.LoadModel("objects/wc/wc_glow_women.obj", "objects/wc/");
	wcGlowMen.LoadModel("objects/wc/wc_glow_men.obj", "objects/wc/");
	wcDoorWomen.LoadModel("objects/wc/wc_door_women.obj", "objects/wc/");
	wcDoorMen.LoadModel("objects/wc/wc_door_men.obj", "objects/wc/");
}

void initShaders() {
	myCustomShader.loadShader("shaders/shaderStart.vert", "shaders/shaderStart.frag");
}


void initUniforms() {
	myCustomShader.useShaderProgram();

	modelLoc        = glGetUniformLocation(myCustomShader.shaderProgram, "model");
	viewLoc         = glGetUniformLocation(myCustomShader.shaderProgram, "view");
	projectionLoc   = glGetUniformLocation(myCustomShader.shaderProgram, "projection");
	normalMatrixLoc = glGetUniformLocation(myCustomShader.shaderProgram, "normalMatrix");
	lightDirLoc     = glGetUniformLocation(myCustomShader.shaderProgram, "lightDir");
	lightColorLoc   = glGetUniformLocation(myCustomShader.shaderProgram, "lightColor");
	ambientColorLoc = glGetUniformLocation(myCustomShader.shaderProgram, "ambientColor");

	
	numPointLightsLoc   = glGetUniformLocation(myCustomShader.shaderProgram, "numPointLights");
	pointLightPosEyeLoc = glGetUniformLocation(myCustomShader.shaderProgram, "pointLightPosEye");
	pointLightColorLoc  = glGetUniformLocation(myCustomShader.shaderProgram, "pointLightColor");
	pointLightAttenLoc  = glGetUniformLocation(myCustomShader.shaderProgram, "pointLightAtten");
	specularStrengthLoc = glGetUniformLocation(myCustomShader.shaderProgram, "specularStrength");
	glUniform1f(specularStrengthLoc, 0.3f);
	emissiveLoc = glGetUniformLocation(myCustomShader.shaderProgram, "emissive");
	glUniform1f(emissiveLoc, 0.0f);

	projection = glm::perspective(glm::radians(55.0f),
		(float)retina_width / (float)retina_height, 0.1f, 200.0f);
	glUniformMatrix4fv(projectionLoc, 1, GL_FALSE, glm::value_ptr(projection));

	glUniform3fv(lightColorLoc, 1, glm::value_ptr(lightColor));
	glUniform3fv(ambientColorLoc, 1, glm::value_ptr(ambientColor));
}

void initLights() {
	// Luna: vine din fata cladirii (dinspre strada, +z) si de sus (+y)
	lightDir   = glm::normalize(glm::vec3(0.3f, 0.7f, 1.0f));
	lightColor = glm::vec3(0.10f, 0.12f, 0.22f);  // albastru inchis, slab

	// Lumina ambientala: foarte putina, barul e intunecat
	ambientColor = glm::vec3(0.03f, 0.03f, 0.045f);

	// Culori si atenuari (Kc, Kl, Kq din tabelul din laboratorul 8)
	glm::vec3 warmBulb(1.5f, 1.08f, 0.63f);         // bec cald, incandescent
	glm::vec3 streetLamp(2.0f, 1.1f, 0.5f);         // felinar cu sodiu, portocaliu
	glm::vec3 attenShort(1.0f, 0.35f, 0.44f);       // raza ~13 m
	glm::vec3 attenLong(1.0f, 0.14f, 0.07f);        // raza ~32 m

	// 3 becuri deasupra bratului lung al tejghelei (Blender y = 8.85 -> OpenGL z = -8.85)
	pointLights.push_back({ glm::vec3(2.5f, 2.6f, -8.85f), warmBulb, attenShort });
	pointLights.push_back({ glm::vec3(5.0f, 2.6f, -8.85f), warmBulb, attenShort });
	pointLights.push_back({ glm::vec3(7.5f, 2.6f, -8.85f), warmBulb, attenShort });

	// cate un bec deasupra fiecarei mese de separeu
	pointLights.push_back({ glm::vec3(11.39f, 2.2f, -0.83f), warmBulb, attenShort });
	pointLights.push_back({ glm::vec3(13.61f, 2.2f, -0.83f), warmBulb, attenShort });
	pointLights.push_back({ glm::vec3(15.25f, 2.2f, -3.20f), warmBulb, attenShort });
	pointLights.push_back({ glm::vec3(15.25f, 2.2f, -5.42f), warmBulb, attenShort });

	// felinarul de pe trotuar, in fata barului
	pointLights.push_back({ glm::vec3(8.0f, 4.0f, 1.6f), streetLamp, attenLong });

	// un bec slab, galbui, deasupra manechinului
	pointLights.push_back({ santaPosition + glm::vec3(0.3f, 2.5f, -0.6f),
		glm::vec3(0.9f, 0.65f, 0.4f), attenShort });

	// lumina rece aruncata de ecranul televizorului in fata lui
	pointLights.push_back({ glm::vec3(6.5f, 2.0f, -0.9f), glm::vec3(0.35f, 0.45f, 0.55f), attenShort });

	// neoanele din bai: lumina rece, verzuie, de tub fluorescent ieftin
	glm::vec3 fluorescent(0.55f, 0.68f, 0.58f);
	pointLights.push_back({ glm::vec3(11.5f, 3.3f, -14.5f), fluorescent, attenShort });
	pointLights.push_back({ glm::vec3(14.5f, 3.3f, -14.5f), fluorescent, attenShort });
	menLightIndex = (int)pointLights.size() - 1;
	menLightBaseColor = fluorescent;
}

void drawObject(gps::Model3D& object, const glm::mat4& modelMatrix, gps::Shader& shader);
glm::mat4 placeInBar(const glm::mat4& sceneMatrix, const glm::vec3& position, float angleDeg);

// Cat de tare lumineaza un neon stricat la momentul t (0 = stins, 1 = normal).
// Merge aproape normal, dar la fiecare 7 secunde "se ineaca" vreo 0.7 secunde.
float brokenNeon(float t) {
	float hum = 0.9f + 0.1f * sinf(t * 2.3f) * sinf(t * 0.9f);
	float cycle = fmodf(t, 7.0f);
	if (cycle < 0.7f)
		return (sinf(t * 47.0f) + sinf(t * 31.0f) > 0.3f) ? hum : 0.05f;
	return hum;
}


//  - usile se deschid cand camera e aproape si se inchid cand pleaca
//  - neonul barbatilor palpaie (si lumina lui, si tubul emisiv)
void updateBathrooms(const glm::mat4& sceneMatrix) {
	glm::vec3 camScene = glm::vec3(glm::inverse(sceneMatrix) * glm::vec4(myCamera.getPosition(), 1.0f));

	for (Door& d : doors) {
		glm::vec2 diff(camScene.x - d.center.x, camScene.z - d.center.z);
		float target = (glm::length(diff) < DOOR_TRIGGER_DIST) ? DOOR_OPEN_ANGLE : 0.0f;
		d.angle += (target - d.angle) * glm::min(1.0f, DOOR_SPEED * deltaTime);
	}

	menFlicker = brokenNeon((float)glfwGetTime());
	if (menLightIndex >= 0)
		pointLights[menLightIndex].color = menLightBaseColor * menFlicker;
}

void drawBathrooms(const glm::mat4& sceneMatrix) {
	drawObject(wcModel, sceneMatrix, myCustomShader);

	// usile: scena * T(balama) * R_y(unghi) -> se rotesc in jurul balamalei
	for (Door& d : doors)
		drawObject(*d.model, placeInBar(sceneMatrix, d.hinge, d.angle), myCustomShader);

	// neoanele din tavan
	glUniform1f(emissiveLoc, 1.0f);
	drawObject(wcGlowWomen, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, menFlicker);
	drawObject(wcGlowMen, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);
}


void drawObject(gps::Model3D& object, const glm::mat4& modelMatrix, gps::Shader& shader) {
	glUniformMatrix4fv(modelLoc, 1, GL_FALSE, glm::value_ptr(modelMatrix));

	normalMatrix = glm::mat3(glm::inverseTranspose(view * modelMatrix));
	glUniformMatrix3fv(normalMatrixLoc, 1, GL_FALSE, glm::value_ptr(normalMatrix));

	object.Draw(shader);
}

// Manechinul: matrice model fixa = scena * T(pozitie) * R_y(unghi)
void drawSanta(const glm::mat4& sceneMatrix) {
	glm::mat4 santaMatrix = glm::translate(sceneMatrix, santaPosition);
	santaMatrix = glm::rotate(santaMatrix, glm::radians(santaAngle), glm::vec3(0.0f, 1.0f, 0.0f));

	glUniform1f(specularStrengthLoc, 0.04f);
	drawObject(santaModel, santaMatrix, myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);
}

glm::mat4 placeInBar(const glm::mat4& sceneMatrix, const glm::vec3& position, float angleDeg) {
	glm::mat4 m = glm::translate(sceneMatrix, position);
	return glm::rotate(m, glm::radians(angleDeg), glm::vec3(0.0f, 1.0f, 0.0f));
}

void drawProps(const glm::mat4& sceneMatrix) {
	// televizorul: carcasa si suportul, iluminate normal
	glm::mat4 tvMatrix = placeInBar(sceneMatrix, tvPosition, tvAngle);
	drawObject(tvModel, tvMatrix, myCustomShader);

	// ecranul si LED-ul: aceeasi matrice, dar "lumineaza singure" (nu depind de becuri)
	glUniform1f(emissiveLoc, 1.0f);
	drawObject(tvScreenModel, tvMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);

	glUniform1f(specularStrengthLoc, 0.15f);
	drawObject(wetSignModel, placeInBar(sceneMatrix, wetSignPosition, wetSignAngle), myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);
}

void renderScene() {
	glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);

	myCustomShader.useShaderProgram();


	view = myCamera.getViewMatrix();
	glUniformMatrix4fv(viewLoc, 1, GL_FALSE, glm::value_ptr(view));

	glm::mat4 sceneMatrix = glm::translate(glm::mat4(1.0f), sceneOffset);
	sceneMatrix = glm::rotate(sceneMatrix, glm::radians(sceneAngleY), glm::vec3(0.0f, 1.0f, 0.0f));
	sceneMatrix = glm::scale(sceneMatrix, glm::vec3(sceneScale));

	updateBathrooms(sceneMatrix);

	// Luminile trebuie sa fie in ACELASI spatiu ca pixelii din shader: spatiul camerei.
	// Le trecem prin aceleasi matrice ca scena (sceneMatrix, apoi view), ca sa se
	// miste odata cu barul cand il rotim cu Q/E.
	glm::mat4 sceneToEye = view * sceneMatrix;

	// luna: e o DIRECTIE, deci folosim doar partea de rotatie (mat3), fara translatie
	glm::vec3 lightDirEye = glm::normalize(glm::mat3(sceneToEye) * lightDir);
	glUniform3fv(lightDirLoc, 1, glm::value_ptr(lightDirEye));

	// becurile: sunt POZITII, deci folosim matricea completa (cu w = 1)
	int n = (int)std::min(pointLights.size(), (size_t)MAX_POINT_LIGHTS);
	std::vector<glm::vec3> posEye(n), colors(n), attens(n);
	for (int i = 0; i < n; i++) {
		posEye[i] = glm::vec3(sceneToEye * glm::vec4(pointLights[i].position, 1.0f));
		colors[i] = pointLights[i].color;
		attens[i] = pointLights[i].attenuation;
	}
	glUniform1i(numPointLightsLoc, n);
	if (n > 0) {
		glUniform3fv(pointLightPosEyeLoc, n, glm::value_ptr(posEye[0]));
		glUniform3fv(pointLightColorLoc, n, glm::value_ptr(colors[0]));
		glUniform3fv(pointLightAttenLoc, n, glm::value_ptr(attens[0]));
	}


	drawObject(barModel, sceneMatrix, myCustomShader);

	drawSanta(sceneMatrix);
	drawProps(sceneMatrix);
	drawBathrooms(sceneMatrix);
}

void cleanup() {
	glfwDestroyWindow(glWindow);
	glfwTerminate();
}


int main(int argc, const char * argv[]) {

	if (!initOpenGLWindow()) {
		glfwTerminate();
		return 1;
	}

	initOpenGLState();
	initObjects();
	initShaders();
	initLights();
	initUniforms();
	myCamera.rotate(pitch, yaw);

	lastFrameTime = glfwGetTime();

	while (!glfwWindowShouldClose(glWindow)) {
		// cat timp a trecut de la cadrul anterior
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
