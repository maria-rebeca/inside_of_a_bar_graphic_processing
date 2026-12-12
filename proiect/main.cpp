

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
#include <glm/gtc/quaternion.hpp> 

#include "Shader.hpp"
#include "Model3D.hpp"
#include "Camera.hpp"

#include <iostream>
#include <vector>
#include <functional>    
#include <algorithm>
#include <fstream>
#include <string>
#include "stb_image.h"            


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

// Becuri: lumini punctiforme
struct PointLight {
	glm::vec3 position;
	glm::vec3 color;
	glm::vec3 attenuation; 
};
std::vector<PointLight> pointLights;
const int MAX_POINT_LIGHTS = 48; 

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

gps::Model3D santaModel;

gps::Model3D santaUpperArm, santaForearm, santaMug;
const glm::vec3 SANTA_SHOULDER(0.270f, 1.420f, 0.000f);  
const glm::vec3 SANTA_ELBOW(0.320f, 1.150f, -0.020f);   
const glm::vec3 SANTA_MUG(0.180f, 1.170f, 0.260f);
float santaShoulderAngle = 0.0f, santaElbowAngle = 0.0f, santaMugTilt = 0.0f;


gps::Model3D entranceModel, entranceGlow, entranceLightsA, entranceLightsB;
gps::Model3D windowsModel, windowsGlow, windowsGlass;

gps::Model3D mainroomModel, mainroomGlow, pinballA, pinballB;
int entranceLampIndex = -1, pinballLightIndex = -1;
const glm::vec3 santaPosition(4.7f, 0.0f, -0.5f);
const float santaAngle = 205.0f;

GLint specularStrengthLoc;

// Televizorul
gps::Model3D tvModel;        
gps::Model3D tvScreenModel;  
const glm::vec3 tvPosition(6.5f, 2.45f, -0.15f);
const float tvAngle = 180.0f;

// Semnul "Wet floor"
gps::Model3D wetSignModel;
const glm::vec3 wetSignPosition(5.3f, 0.0f, -0.5f);
const float wetSignAngle = 210.0f;

gps::Model3D fanBody;    
gps::Model3D fanRotor; 
gps::Model3D fanGlow;    
const glm::vec3 fanPosition(7.0f, 3.6f, -5.0f);  
const float FAN_ROTOR_DROP = 0.60f;              
const float FAN_MAX_SPEED = 200.0f;             
const float FAN_INERTIA = 0.6f;                
bool fanOn = true;                               
float fanSpeed = 0.0f;                          
float fanAngle = 0.0f;                           

// Rafturile cu sticle + frigiderul de bere
gps::Model3D shelfBottles;   
gps::Model3D glassware;      
gps::Model3D fridgeModel;   
gps::Model3D fridgeGlow;     
gps::Model3D fridgeDoor;     
gps::Model3D fridgeGlass;    
const glm::vec3 fridgeHinge(1.92f, 0.0f, -10.31f);  
const float FRIDGE_OPEN_ANGLE = 100.0f;
bool fridgeOpen = false;                          
float fridgeDoorAngle = 0.0f;
int fridgeLightIndex = -1;
const glm::vec3 fridgeLightBase(0.55f, 0.65f, 0.78f);

// Frigiderul Coca-Cola
gps::Model3D cokeFridge, cokeFridgeGlow, cokeFridgeDoor, cokeFridgeGlass;
gps::Model3D drinkModels[3];                         
const char* DRINK_NAMES[3] = { "Coca-Cola", "Sprite", "Fanta" };
const glm::vec3 cokeHinge(0.54f, 0.0f, -10.31f);     
const glm::vec3 cokeFront(0.86f, 0.0f, -10.31f);     
const float COKE_OPEN_ANGLE = -100.0f;             
bool cokeOpen = false;
float cokeDoorAngle = 0.0f;
int cokeLightIndex = -1;
const glm::vec3 cokeLightBase(0.62f, 0.62f, 0.70f);

struct DrinkSlot {
	int type;          
	glm::vec3 pos;     
	bool taken;    
};
std::vector<DrinkSlot> drinkSlots;                   
int selectedDrink = 0;                               
int heldSlot = -1;                                   
float grabT = 0.0f;                              
bool returning = false;                              
const float GRAB_TIME = 0.5f;                       
const float GRAB_DIST = 2.2f;                        
const glm::vec3 HAND_POS(0.20f, -0.22f, -0.42f);     
glm::vec3 camScenePos;                            


gps::Model3D counterProps;   
gps::Model3D counterGlass;   
gps::Model3D tapHandle;      
gps::Model3D tapBeer;       
gps::Model3D tapFoam;    
gps::Model3D tapStream;     
const glm::vec3 TAP_PIVOT(3.0f, 1.565f, -8.90f);    
const glm::vec3 BEER_BASE(3.0f, 1.170f, -8.90f);
const glm::vec3 SPOUT_TIP(3.0f, 1.500f, -8.90f);
const float BEER_HEIGHT = 0.13f;                    
const float POUR_TIME = 4.0f, DRINK_TIME = 2.5f;    

gps::Model3D tapMug;                                
const glm::vec3 MUG_BASE(3.0f, 1.162f, -8.90f);     
const glm::vec3 HAND_MUG(-0.21f, -0.25f, -0.46f);    
const glm::vec3 MOUTH_MUG(-0.04f, -0.20f, -0.36f);  
bool mugHeld = false, mugReturning = false;
float mugT = 0.0f;                                 
float mugDrink = 0.0f;                          
const float HANDLE_PULL_ANGLE = -35.0f;           


gps::Model3D phoneBooth;   
gps::Model3D phoneBoothGlass;  
gps::Model3D phoneBoothGlow;  



gps::Model3D coatsModel;


gps::Model3D treeModel;
gps::Model3D treeLightsA, treeLightsB;
const glm::vec3 TREE_LIGHT_POS(11.3f, 1.6f, -9.95f);   
const glm::vec3 treeLightBase(0.55f, 0.42f, 0.25f);
int treeLightIndex = -1;
float treeA = 1.0f, treeB = 0.0f;                   


gps::Model3D lounge;           
gps::Model3D loungeGlow;        
gps::Model3D jukeGlowA, jukeGlowB;  
gps::Model3D jukeRecord;        
gps::Model3D jukeGlass;        
const glm::vec3 RECORD_POS(22.55f, 1.02f, -5.46f);
const glm::vec3 jukeLightBase(0.70f, 0.30f, 0.10f);
const glm::vec3 candleLightBase(0.45f, 0.28f, 0.10f);
bool jukeboxOn = true;      
float recordAngle = 0.0f;     
float jukeA = 1.0f, jukeB = 1.0f;
int jukeLightIndex = -1, firstCandleIndex = -1;


gps::Model3D kitchen;           
gps::Model3D kitchenGlow;       
gps::Model3D kitchenNeonB;     
gps::Model3D burnerFlames;      
gps::Model3D potLid;      
gps::Model3D kfanBlades;      
gps::Model3D steamModel;       
const glm::vec3 LID_POS(1.050f, 1.353f, -15.630f);
const glm::vec3 SMOKE_POS(2.500f, 0.920f, -15.400f);
const glm::vec3 KFAN_POS(5.820f, 2.750f, -12.000f);
const glm::vec3 neonKitchenBase(0.80f, 0.88f, 0.85f); 
const glm::vec3 flameLightBase(0.20f, 0.30f, 0.70f);    
bool stoveOn = true;          
float stoveHeat = 1.0f;    
float kfanAngle = 0.0f;
float lidLift = 0.0f, lidTilt = 0.0f;
int kitchenNeonBIndex = -1, flameLightIndex = -1;
float neonB = 1.0f;


struct Particle {
	glm::vec3 pos, vel;
	float age, life, size;
	float grey;                
	float grow;               
	float ceiling;           
};
std::vector<Particle> particles;
float steamTimer = 0.0f, smokeTimer = 0.0f;


gps::Model3D storage;          
gps::Model3D bulbCord, bulbGlow;  
gps::Model3D mouseBody, mouseTail; 
const glm::vec3 BULB_PIVOT(7.90f, 3.60f, -14.45f);  
const float BULB_CORD = 0.96f;                       
const glm::vec3 bulbLightBase(1.00f, 0.72f, 0.38f);
float bulbSwing = 0.0f;                              
int bulbLightIndex = -1;

struct MouseStop { glm::vec2 p; float wait; float speed; }; 
const MouseStop mousePath[] = {
	{ glm::vec2(10.25f, -13.30f), 4.0f, 0.0f },  
	{ glm::vec2(9.87f, -13.30f), 1.6f, 0.25f },  
	{ glm::vec2(9.20f, -13.40f), 0.6f, 0.6f },   
	{ glm::vec2(8.55f, -13.95f), 2.5f, 0.5f },  
	{ glm::vec2(7.70f, -14.30f), 0.8f, 0.5f },  
	{ glm::vec2(7.10f, -14.05f), 1.5f, 0.4f },  
	{ glm::vec2(8.10f, -14.40f), 0.0f, 1.3f },   
	{ glm::vec2(9.60f, -13.30f), 0.0f, 1.3f },   
	{ glm::vec2(10.25f, -13.30f), 0.0f, 0.9f }, 
};
const float MOUSE_WALL_X = 9.918f;   
const int MOUSE_STOPS = sizeof(mousePath) / sizeof(mousePath[0]);
const glm::vec3 MOUSE_TAIL_BASE(-0.050f, 0.022f, 0.0f);   
glm::vec2 mousePos = mousePath[0].p;
int mouseNext = 1;              
float mouseWait = 2.0f;       
float mouseYaw = 180.0f;       
bool mouseMoving = false;
bool mouseHidden = true;


gps::Model3D roofModel;         
gps::Model3D roofLightsA, roofLightsB;   
gps::Model3D openBorderA, openBorderB;   
float openChase = 0.0f;                 
gps::Model3D townModel;         
gps::Model3D townGlow;          
gps::Model3D townHotel;         
gps::Model3D townCross;         
gps::Model3D snowModel;     
const glm::vec3 CHIMNEY_POS(2.70f, 5.60f, -15.00f);
const float SNOW_HEIGHT = 14.0f; 
int hotelLightIndex = -1, crossLightIndex = -1, barSignLightIndex = -1;
glm::vec3 hotelLightBase(1.2f, 0.35f, 0.6f), crossLightBase(0.25f, 1.1f, 0.4f), barSignLightBase(1.4f, 0.25f, 0.2f);
float hotelNeon = 1.0f, crossGlow = 1.0f, chimneyTimer = 0.0f;

// Efecte
bool fogOn = true;              // F - ceata
bool snowOn = true;             // C - ninsoare
bool shadowsOn = true;          // H - umbre
bool flatShadingOn = false;     // 7 - umbrire flat / smooth
const glm::vec3 FOG_COLOR(0.05f, 0.055f, 0.08f);   
const float FOG_DENSITY = 0.018f;
GLint fogDensityLoc, fogColorLoc, flatShadingLoc, shadowsOnLoc, lightSpaceLoc, shadowMapLoc;

// UMBRE 
const unsigned int SHADOW_SIZE = 4096;
GLuint shadowFBO = 0, depthMapTexture = 0;
gps::Shader depthShader;
GLint depthModelLoc, depthLightSpaceLoc;
bool shadowPass = false; 
glm::mat4 lightSpaceTrMatrix;

// CERUL (skybox): un cub cu o textura cubemap (6 imagini)
gps::Shader skyboxShader;
GLuint skyboxVAO = 0, skyboxVBO = 0, skyboxTexture = 0;


gps::Model3D poolRoom;          
gps::Model3D poolGlow;          
gps::Model3D ballModels[16];    
gps::Model3D cueModel;          
gps::Model3D dartModel;         


struct SpotLight {
	glm::vec3 position;   
	glm::vec3 direction; 
	glm::vec3 color;
	float cosInner, cosOuter;
};
const int MAX_SPOT_LIGHTS = 10;  
std::vector<SpotLight> spotLights;
GLint numSpotLightsLoc, spotPosEyeLoc, spotDirEyeLoc, spotColorLoc, spotCutoffLoc;

const glm::vec2 TABLE_A_C(18.4f, -9.0f);        
const float TABLE_TOP = 0.80f;                  
const float BALL_R = 0.0286f;                  
const float HALF_W = 0.635f, HALF_L = 1.27f;    
const float FRICTION = 0.55f;                   
const float E_BALL = 0.95f, E_CUSHION = 0.75f;  
const float POCKET_R = 0.065f;                  
struct Ball {
	glm::vec2 p, v;       
	glm::quat q;          
	bool pocketed;        
	float sink;           
	glm::vec2 pocket;     
};
Ball balls[16];
bool poolBroken = false;                        
bool cueActive = false, cueStruck = false;     
float cueT = 0.0f, cueSpeed = 0.0f;
glm::vec2 cueAim(0.0f, -1.0f), cueOrigin(0.0f);
void poolRerack();
void poolShot();


const glm::vec3 BOARD_FACE(23.78f, 1.73f, -13.5f);   
const glm::vec3 DART_HAND(21.15f, 1.72f, -13.42f);    
const float DART_FLIGHT = 0.45f;                      
struct Dart { glm::vec3 from, to; float t; };
std::vector<Dart> thrownDarts;
void throwDart();

enum BeerState { BEER_IDLE, BEER_POURING, BEER_DRINKING };
BeerState beerState = BEER_IDLE;
float beerFill = 0.0f;
float handleAngle = 0.0f;

void beerButton() { //T
	if (beerState == BEER_POURING) { beerState = BEER_IDLE; return; }
	if (mugHeld) {
		if (mugReturning || mugT < 1.0f || beerState == BEER_DRINKING) return;
		if (beerFill > 0.01f) { beerState = BEER_DRINKING; std::cout << "Noroc!" << std::endl; }
		else std::cout << "Halba e goala - pune-o sub robinet (Y)." << std::endl;
		return;
	}
	if (beerFill < 1.0f) {
		beerState = BEER_POURING;
		std::cout << "Se toarna berea..." << std::endl;
	} else {
		std::cout << "Halba e plina - ia-o in mana (Y) si bea (T)." << std::endl;
	}
}


void mugButton() { //Y
	if (mugHeld) {
		if (mugReturning || mugT < 1.0f || beerState == BEER_DRINKING) return;
		if (glm::distance(camScenePos, MUG_BASE) > GRAB_DIST) { std::cout << "Esti prea departe de robinet." << std::endl; return; }
		mugReturning = true;
		return;
	}
	if (beerState == BEER_POURING) { std::cout << "Asteapta sa se umple halba." << std::endl; return; }
	if (glm::distance(camScenePos, MUG_BASE) > GRAB_DIST) { std::cout << "Esti prea departe de halba." << std::endl; return; }
	mugHeld = true;
	mugReturning = false;
	mugT = 0.0f;
	std::cout << "Ai luat halba. (T = bei, Y = o pui la loc)" << std::endl;
}


int nextSlotOfType(int type) {
	for (int i = 0; i < (int)drinkSlots.size(); i++)
		if (drinkSlots[i].type == type && !drinkSlots[i].taken)
			return i;
	return -1;
}

void selectDrink(int type) {
	selectedDrink = type;
	std::cout << "Ai ales: " << DRINK_NAMES[type] << " (G = o iei din frigider)" << std::endl;
}

void grabOrReturnDrink() {
	if (heldSlot >= 0) {
		if (returning || grabT < 1.0f) return;
		if (!cokeOpen) { std::cout << "Deschide usa frigiderului (N) ca sa pui sticla la loc." << std::endl; return; }
		returning = true;
		return;
	}
	if (!cokeOpen) { std::cout << "Usa frigiderului e inchisa - apasa N." << std::endl; return; }
	if (glm::distance(camScenePos, cokeFront) > GRAB_DIST) {
		std::cout << "Esti prea departe de frigider." << std::endl;
		return;
	}
	int s = nextSlotOfType(selectedDrink);
	if (s < 0) { std::cout << "Nu mai e " << DRINK_NAMES[selectedDrink] << "!" << std::endl; return; }
	heldSlot = s;
	drinkSlots[s].taken = true;    // nu o mai desenam in frigider
	grabT = 0.0f;
	returning = false;
	std::cout << "Ai luat un " << DRINK_NAMES[selectedDrink] << ". (G = il pui la loc)" << std::endl;
}

void loadDrinkSlots(const char* path) {
	std::ifstream f(path);
	DrinkSlot s;
	s.taken = false;
	while (f >> s.type >> s.pos.x >> s.pos.y >> s.pos.z)
		drinkSlots.push_back(s);
	std::cout << "Sticle in frigiderul Coca-Cola: " << drinkSlots.size() << std::endl;
}

GLint alphaLoc; // opacitatea (1 = opac, < 1 = sticla)

// cat de mult lumineaza singur obiectul desenat (0 = deloc, 1 = complet)
GLint emissiveLoc;
GLint clipPlaneLoc;


gps::Model3D wcModel;
gps::Model3D wcGlowWomen, wcGlowMen;
gps::Model3D wcDoorWomen, wcDoorMen;
gps::Model3D storageDoor;


struct Door {
	gps::Model3D* model;
	glm::vec3 hinge;
	glm::vec3 center;
	float angle;
};

Door doors[3] = {
	{ &wcDoorWomen, glm::vec3(11.06f, 0.0f, -13.0f), glm::vec3(11.5f, 0.0f, -13.0f), 0.0f },
	{ &wcDoorMen,   glm::vec3(14.06f, 0.0f, -13.0f), glm::vec3(14.5f, 0.0f, -13.0f), 0.0f },
	{ &storageDoor, glm::vec3(7.06f, 0.0f, -13.0f),  glm::vec3(7.5f, 0.0f, -13.0f),  0.0f },
};
const float DOOR_OPEN_ANGLE = 80.0f;
const float DOOR_TRIGGER_DIST = 1.8f;
const float DOOR_SPEED = 3.0f;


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


//  SURSE DE LUMINA (tasta U): toate / doar luna (lumina directionala) / doar becurile (punctiforme + spot)
int lightMode = 0;
const char* LIGHT_MODE_NAMES[3] = { "toate luminile", "doar luna (lumina directionala)", "doar becurile si spoturile" };

float santaPhase = 0.0f;


struct TourEvent { float at; std::function<void()> fn; }; // at = secunde dupa sosire
struct TourStop {
	glm::vec3 pos; float yaw, pitch;
	float hold; // cat sta pe loc (0 = doar trece prin punct)
	const char* caption; 
	std::vector<TourEvent> events;
	std::function<void(float)> during; 
	float travel; // cate secunde dureaza drumul pana aici
	float fixedTravel = 0.0f;
};
std::vector<TourStop> tour;
std::vector<float> tourArrive, tourDepart;
std::vector<size_t> tourFired; // cate actiuni s-au executat deja la fiecare oprire
bool tourOn = false;
float tourTime = 0.0f;
int tourCaption = -1;
void mugButton();

TourStop stop(glm::vec3 pos, float yaw, float pitch, float hold, const char* caption,
              std::vector<TourEvent> events = {}, std::function<void(float)> during = nullptr) {
	return TourStop{ pos, yaw, pitch, hold, caption, events, during, 0.0f };
}
TourStop via(glm::vec3 pos, float yaw, float pitch) { return stop(pos, yaw, pitch, 0.0f, nullptr); }
TourStop timed(TourStop s, float seconds) { s.fixedTravel = seconds; return s; } 


void restartMouse() {
	mousePos = mousePath[0].p; mouseNext = 1; mouseWait = 0.3f; mouseHidden = true;
}

void buildTour() {
	tour = {
		stop(glm::vec3(6.0f, 30.0f, -24.0f), 90.0f, -50.0f, 1.0f, "Orasul noaptea, ninge",
			{ { 0.0f, [] { stoveOn = false; } } }),
		timed(stop(glm::vec3(1.5f, 1.8f, 5.0f), 160.0f, 3.0f, 1.5f, "Strada: farmacia, blocul, masina"), 9.0f),
		timed(via(glm::vec3(1.5f, 1.6f, 1.6f), -90.0f, 2.0f), 4.0f),
		via(glm::vec3(1.5f, 1.6f, -0.4f), -90.0f, 4.0f),
		via(glm::vec3(2.2f, 1.6f, -1.3f), -20.0f, 0.0f),
		via(glm::vec3(3.4f, 1.6f, -1.9f), -70.0f, -4.0f),
		via(glm::vec3(3.3f, 1.6f, -4.6f), -110.0f, -6.0f),
		via(glm::vec3(2.0f, 1.6f, -7.6f), -120.0f, -10.0f),
		via(glm::vec3(0.7f, 1.55f, -8.4f), -95.0f, -15.0f),
		stop(glm::vec3(0.8f, 1.5f, -9.1f), -90.0f, -18.0f, 2.3f, "Frigiderul: deschidem usa si luam un Sprite",
			{ { 0.1f, [] { cokeOpen = true; } }, { 0.6f, [] { selectDrink(1); } }, { 0.9f, [] { grabOrReturnDrink(); } },
			  { 1.8f, [] { cokeOpen = false; } } }),
		via(glm::vec3(0.95f, 1.6f, -9.75f), -10.0f, -10.0f),
		stop(glm::vec3(3.0f, 1.58f, -9.45f), 90.0f, -34.0f, 8.4f, "Dozatorul: umplem halba, o luam in mana si o bem",
			{ { 0.1f, [] { if (beerFill >= 1.0f) beerFill = 0.0f; beerButton(); } },
			  { 4.25f, [] { mugButton(); } },
			  { 4.9f, [] { beerButton(); } },
			  { 7.8f, [] { mugButton(); } } }),
		via(glm::vec3(1.4f, 1.6f, -9.4f), 150.0f, 0.0f),
		via(glm::vec3(0.7f, 1.6f, -8.5f), 90.0f, 0.0f),
		via(glm::vec3(1.7f, 1.6f, -7.6f), 10.0f, 0.0f),
		via(glm::vec3(11.3f, 1.6f, -7.4f), 0.0f, 0.0f),
		via(glm::vec3(15.2f, 1.6f, -8.4f), 0.0f, -10.0f),
		stop(glm::vec3(17.0f, 1.95f, -7.1f), -52.0f, -28.0f, 4.0f, "Biliard: fizica bilelor si coliziuni",
			{ { 0.2f, [] { poolShot(); } } }),
		via(glm::vec3(20.0f, 1.6f, -7.0f), 90.0f, 0.0f),
		stop(glm::vec3(21.2f, 1.5f, -3.0f), -59.0f, -10.0f, 0.5f, "Lounge: tonomatul, canapelele",
			{ { 0.0f, [] { jukeboxOn = true; } } }),
		via(glm::vec3(15.0f, 1.6f, -4.0f), -110.0f, 0.0f),
		via(glm::vec3(14.5f, 1.6f, -10.2f), -90.0f, 0.0f),
		via(glm::vec3(14.5f, 1.6f, -12.0f), -90.0f, 0.0f),
		stop(glm::vec3(14.5f, 1.6f, -13.6f), -60.0f, 0.0f, 1.5f, "Baia barbatilor: usa se deschide singura, neonul palpaie"),
		via(glm::vec3(14.5f, 1.6f, -12.4f), 150.0f, 0.0f),
		via(glm::vec3(13.5f, 1.6f, -12.1f), 180.0f, 0.0f),
		stop(glm::vec3(7.5f, 1.6f, -12.2f), -90.0f, -10.0f, 0.0f, nullptr, { { 0.0f, [] { restartMouse(); } } }),
		via(glm::vec3(7.5f, 1.2f, -13.5f), -30.0f, -15.0f),
		stop(glm::vec3(9.45f, 0.25f, -13.6f), 30.0f, -18.0f, 3.5f, "Magazia: soricelul iese din gaura (plan de decupare)"),
		via(glm::vec3(7.5f, 1.2f, -13.5f), 90.0f, 0.0f),
		via(glm::vec3(7.6f, 1.6f, -12.1f), 0.0f, 0.0f),
		via(glm::vec3(13.6f, 1.6f, -12.0f), 0.0f, 0.0f),
		via(glm::vec3(14.5f, 1.6f, -10.3f), 120.0f, 0.0f),
		via(glm::vec3(12.5f, 1.6f, -7.6f), 180.0f, 0.0f),
		via(glm::vec3(1.7f, 1.6f, -7.6f), 180.0f, 0.0f),
		via(glm::vec3(0.7f, 1.6f, -8.7f), -60.0f, 0.0f),
		via(glm::vec3(2.0f, 1.6f, -9.8f), -70.0f, 0.0f),
		via(glm::vec3(2.5f, 1.65f, -11.2f), -90.0f, -8.0f),
		stop(glm::vec3(2.4f, 1.75f, -12.5f), -95.0f, -20.0f, 5.0f, "Bucataria: aragazul porneste, capacul salta, iese abur",
			{ { 0.0f, [] { stoveOn = true; } } }),
	};
	for (size_t i = 1; i < tour.size(); i++)
		tour[i].travel = (tour[i].fixedTravel > 0.0f) ? tour[i].fixedTravel
			: glm::max(1.2f, glm::distance(tour[i].pos, tour[i - 1].pos) / 1.5f);
	tour[0].travel = 0.0f;
	tourArrive.resize(tour.size()); tourDepart.resize(tour.size());
	float t = 0.0f;
	for (size_t i = 0; i < tour.size(); i++) {
		t += tour[i].travel; tourArrive[i] = t;
		t += tour[i].hold;   tourDepart[i] = t;
		if (tour[i].caption) std::cout << "  " << (int)tourArrive[i] << " s: " << tour[i].caption << std::endl;
	}
}

void setCameraPose(glm::vec3 pos, float newYaw, float newPitch) {
	yaw = newYaw; pitch = newPitch;
	myCamera = gps::Camera(pos, pos + glm::vec3(0.0f, 0.0f, -1.0f), glm::vec3(0.0f, 1.0f, 0.0f));
	myCamera.rotate(pitch, yaw);
}

void startTour(float seek = 0.0f) {
	if (tour.empty()) buildTour();
	tourOn = true; tourTime = 0.0f; tourCaption = -1;
	tourFired.assign(tour.size(), 0);
	sceneAngleY = 0.0f; sceneScale = 1.0f; sceneOffset = glm::vec3(0.0f);
	fogOn = false; snowOn = true; shadowsOn = true; flatShadingOn = false; lightMode = 0;
	glPolygonMode(GL_FRONT_AND_BACK, GL_FILL);
	tourTime = seek;
	std::cout << "=== Tur pornit (" << (int)tourDepart.back() << " s). L = opresti turul ===" << std::endl;
}

void stopTour() {
	tourOn = false;
	sceneAngleY = 0.0f; sceneScale = 1.0f; sceneOffset = glm::vec3(0.0f);
	glPolygonMode(GL_FRONT_AND_BACK, GL_FILL);
	lightMode = 0; fogOn = false; flatShadingOn = false;
	firstMouse = true;
	glfwSetWindowTitle(glWindow, "Bar - Proiect PG");
	std::cout << "=== Tur oprit ===" << std::endl;
}

// Hermite pe [0,1]: m0/m1 = panta la capete (0 = pleaca/ajunge din repaus, 1 = trece mai departe)
float tourEase(float u, float m0, float m1) {
	float u2 = u * u, u3 = u2 * u;
	return (u3 - 2.0f * u2 + u) * m0 + (-2.0f * u3 + 3.0f * u2) + (u3 - u2) * m1;
}

void updateTour() {
	if (!tourOn) return;
	tourTime += glm::min(deltaTime, 0.1f);
	int n = (int)tour.size();
	if (tourTime >= tourDepart[n - 1]) { stopTour(); return; }

	// actiunile ale caror momente au trecut (in ordine)
	for (int i = 0; i < n && tourArrive[i] <= tourTime; i++) {
		std::vector<TourEvent>& ev = tour[i].events;
		while (tourFired[i] < ev.size() && tourArrive[i] + ev[tourFired[i]].at <= tourTime)
			ev[tourFired[i]++].fn();
	}

	int i = 0; // oprire
	while (tourDepart[i] <= tourTime) i++;
	int cap = i;
	while (cap < n - 1 && tour[cap].caption == nullptr) cap++;
	if (cap != tourCaption) {
		tourCaption = cap;
		std::string title = std::string("Tur: ") + tour[cap].caption;
		glfwSetWindowTitle(glWindow, title.c_str());
		std::cout << "[tur " << (int)tourTime << " s] " << tour[cap].caption << std::endl;
	}

	if (tourTime >= tourArrive[i]) {  // sta pe loc
		setCameraPose(tour[i].pos, tour[i].yaw, tour[i].pitch);
		if (tour[i].during) tour[i].during(tourTime - tourArrive[i]);
		return;
	}
	float u = (tourTime - tourDepart[i - 1]) / tour[i].travel;
	float m0 = (tour[i - 1].hold > 0.0f || i - 1 == 0) ? 0.0f : 1.0f;
	float m1 = (tour[i].hold > 0.0f || i == n - 1) ? 0.0f : 1.0f;
	float e = tourEase(u, m0, m1);
	
	glm::vec3 p1 = tour[i - 1].pos, p2 = tour[i].pos;
	glm::vec3 p0 = (i - 2 < 0 || tour[i - 1].hold > 0.0f) ? p1 : tour[i - 2].pos;
	glm::vec3 p3 = (i + 1 > n - 1 || tour[i].hold > 0.0f) ? p2 : tour[i + 1].pos;
	glm::vec3 pos = 0.5f * ((2.0f * p1) + (-p0 + p2) * e + (2.0f * p0 - 5.0f * p1 + 4.0f * p2 - p3) * e * e +
	                        (-p0 + 3.0f * p1 - 3.0f * p2 + p3) * e * e * e);
	float dy = fmodf(tour[i].yaw - tour[i - 1].yaw + 540.0f, 360.0f) - 180.0f;  // pe drumul cel mai scurt
	setCameraPose(pos, tour[i - 1].yaw + dy * e, glm::mix(tour[i - 1].pitch, tour[i].pitch, e));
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
	case GLFW_KEY_7: flatShadingOn = !flatShadingOn; break;              // umbrire flat / smooth
	case GLFW_KEY_F: fogOn = !fogOn; break;                              // ceata
	case GLFW_KEY_C: snowOn = !snowOn; break;                            // ninsoarea
	case GLFW_KEY_H: shadowsOn = !shadowsOn; break;                      // umbrele
	case GLFW_KEY_V: fanOn = !fanOn; break;                              // ventilatorul
	case GLFW_KEY_B: fridgeOpen = !fridgeOpen; break;                    // usa frigiderului de bere
	case GLFW_KEY_N: cokeOpen = !cokeOpen; break;                        // usa frigiderului Coca-Cola
	case GLFW_KEY_4: selectDrink(0); break;                              // alegi Cola
	case GLFW_KEY_5: selectDrink(1); break;                              //       Sprite
	case GLFW_KEY_6: selectDrink(2); break;                              //       Fanta
	case GLFW_KEY_G: grabOrReturnDrink(); break;                         // iei sticla / o pui la loc
	case GLFW_KEY_T: beerButton(); break;                                // dozatorul: torni / bei berea
	case GLFW_KEY_Y: mugButton(); break;                                 // iei halba in mana / o pui la loc
	case GLFW_KEY_U:                                                     // sursele de lumina
		lightMode = (lightMode + 1) % 3;
		std::cout << "Lumini: " << LIGHT_MODE_NAMES[lightMode] << std::endl;
		break;
	case GLFW_KEY_L: if (tourOn) stopTour(); else startTour(); break;    // turul de prezentare
	case GLFW_KEY_P: poolShot(); break;                                  // biliard: lovesti bila alba
	case GLFW_KEY_R: poolRerack(); break;                                // biliard: aranjezi bilele in triunghi
	case GLFW_KEY_O: throwDart(); break;                                 // darts: arunci o sageata
	case GLFW_KEY_J: jukeboxOn = !jukeboxOn; break;                      // pornesti / opresti tonomatul
	case GLFW_KEY_K: stoveOn = !stoveOn; break;                          // bucataria: aragazul pornit / oprit
	case GLFW_KEY_M:
		mouseCaptured = !mouseCaptured;
		glfwSetInputMode(window, GLFW_CURSOR, mouseCaptured ? GLFW_CURSOR_DISABLED : GLFW_CURSOR_NORMAL);
		firstMouse = true;
		break;
	}
}


void mouseCallback(GLFWwindow* window, double xpos, double ypos) {
	if (!mouseCaptured || tourOn) return;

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
	if (tourOn) return;
	float step = cameraSpeed * deltaTime;
	if (pressedKeys[GLFW_KEY_LEFT_SHIFT]) step *= 3.0f;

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
	glfwWindowHint(GLFW_SAMPLES, 4); //antialiasing

	glWindow = glfwCreateWindow(glWindowWidth, glWindowHeight, "Bar - Proiect PG", NULL, NULL);
	if (!glWindow) {
		fprintf(stderr, "ERROR: could not open window with GLFW3\n");
		glfwTerminate();
		return false;
	}

	//cand se intampla x, cheama functia mea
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

	//afla cati pixeli are fereastra in realitate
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
	santaUpperArm.LoadModel("objects/santa/santa_upper_arm.obj", "objects/santa/");
	santaForearm.LoadModel("objects/santa/santa_forearm.obj", "objects/santa/");
	santaMug.LoadModel("objects/santa/santa_mug.obj", "objects/santa/");
	entranceModel.LoadModel("objects/entrance/entrance.obj", "objects/entrance/");
	entranceGlow.LoadModel("objects/entrance/entrance_glow.obj", "objects/entrance/");
	entranceLightsA.LoadModel("objects/entrance/entrance_lights_a.obj", "objects/entrance/");
	entranceLightsB.LoadModel("objects/entrance/entrance_lights_b.obj", "objects/entrance/");
	mainroomModel.LoadModel("objects/mainroom/mainroom.obj", "objects/mainroom/");
	mainroomGlow.LoadModel("objects/mainroom/mainroom_glow.obj", "objects/mainroom/");
	pinballA.LoadModel("objects/mainroom/pinball_a.obj", "objects/mainroom/");
	pinballB.LoadModel("objects/mainroom/pinball_b.obj", "objects/mainroom/");
	windowsModel.LoadModel("objects/entrance/windows.obj", "objects/entrance/");
	windowsGlow.LoadModel("objects/entrance/windows_glow.obj", "objects/entrance/");
	windowsGlass.LoadModel("objects/entrance/windows_glass.obj", "objects/entrance/");

	tvModel.LoadModel("objects/tv/tv.obj", "objects/tv/");
	tvScreenModel.LoadModel("objects/tv/tv_screen.obj", "objects/tv/");
	wetSignModel.LoadModel("objects/wet_sign/wet_sign.obj", "objects/wet_sign/");

	fanBody.LoadModel("objects/fan/fan_body.obj", "objects/fan/");
	fanRotor.LoadModel("objects/fan/fan_rotor.obj", "objects/fan/");
	fanGlow.LoadModel("objects/fan/fan_glow.obj", "objects/fan/");

	shelfBottles.LoadModel("objects/shelves/shelf_bottles.obj", "objects/shelves/");
	glassware.LoadModel("objects/shelves/glassware.obj", "objects/shelves/");
	fridgeModel.LoadModel("objects/shelves/fridge.obj", "objects/shelves/");
	fridgeGlow.LoadModel("objects/shelves/fridge_glow.obj", "objects/shelves/");
	fridgeDoor.LoadModel("objects/shelves/fridge_door.obj", "objects/shelves/");
	fridgeGlass.LoadModel("objects/shelves/fridge_glass.obj", "objects/shelves/");

	cokeFridge.LoadModel("objects/shelves/coke_fridge.obj", "objects/shelves/");
	cokeFridgeGlow.LoadModel("objects/shelves/coke_fridge_glow.obj", "objects/shelves/");
	cokeFridgeDoor.LoadModel("objects/shelves/coke_fridge_door.obj", "objects/shelves/");
	cokeFridgeGlass.LoadModel("objects/shelves/coke_fridge_glass.obj", "objects/shelves/");
	drinkModels[0].LoadModel("objects/shelves/coke_bottle.obj", "objects/shelves/");
	drinkModels[1].LoadModel("objects/shelves/sprite_bottle.obj", "objects/shelves/");
	drinkModels[2].LoadModel("objects/shelves/fanta_bottle.obj", "objects/shelves/");
	loadDrinkSlots("objects/shelves/coke_slots.txt");

	counterProps.LoadModel("objects/counter/counter_props.obj", "objects/counter/");
	counterGlass.LoadModel("objects/counter/counter_glass.obj", "objects/counter/");
	tapHandle.LoadModel("objects/counter/tap_handle.obj", "objects/counter/");
	tapBeer.LoadModel("objects/counter/tap_beer.obj", "objects/counter/");
	tapMug.LoadModel("objects/counter/tap_mug.obj", "objects/counter/");
	tapFoam.LoadModel("objects/counter/tap_foam.obj", "objects/counter/");
	tapStream.LoadModel("objects/counter/tap_stream.obj", "objects/counter/");

	phoneBooth.LoadModel("objects/phonebooth/phonebooth.obj", "objects/phonebooth/");
	phoneBoothGlass.LoadModel("objects/phonebooth/phonebooth_glass.obj", "objects/phonebooth/");
	phoneBoothGlow.LoadModel("objects/phonebooth/phonebooth_glow.obj", "objects/phonebooth/");
	coatsModel.LoadModel("objects/coats/coats.obj", "objects/coats/");
	treeModel.LoadModel("objects/tree/tree.obj", "objects/tree/");
	treeLightsA.LoadModel("objects/tree/tree_lights_a.obj", "objects/tree/");
	treeLightsB.LoadModel("objects/tree/tree_lights_b.obj", "objects/tree/");

	lounge.LoadModel("objects/lounge/lounge.obj", "objects/lounge/");
	loungeGlow.LoadModel("objects/lounge/lounge_glow.obj", "objects/lounge/");
	jukeGlowA.LoadModel("objects/lounge/juke_glow_a.obj", "objects/lounge/");
	jukeGlowB.LoadModel("objects/lounge/juke_glow_b.obj", "objects/lounge/");
	jukeRecord.LoadModel("objects/lounge/juke_record.obj", "objects/lounge/");
	jukeGlass.LoadModel("objects/lounge/juke_glass.obj", "objects/lounge/");

	kitchen.LoadModel("objects/kitchen/kitchen.obj", "objects/kitchen/");
	kitchenGlow.LoadModel("objects/kitchen/kitchen_glow.obj", "objects/kitchen/");
	kitchenNeonB.LoadModel("objects/kitchen/kitchen_neon_b.obj", "objects/kitchen/");
	burnerFlames.LoadModel("objects/kitchen/burner_flames.obj", "objects/kitchen/");
	potLid.LoadModel("objects/kitchen/pot_lid.obj", "objects/kitchen/");
	kfanBlades.LoadModel("objects/kitchen/kfan_blades.obj", "objects/kitchen/");
	steamModel.LoadModel("objects/kitchen/steam.obj", "objects/kitchen/");

	storage.LoadModel("objects/storage/storage.obj", "objects/storage/");
	storageDoor.LoadModel("objects/storage/storage_door.obj", "objects/storage/");
	bulbCord.LoadModel("objects/storage/storage_bulb.obj", "objects/storage/");
	bulbGlow.LoadModel("objects/storage/storage_bulb_glow.obj", "objects/storage/");
	mouseBody.LoadModel("objects/storage/mouse_body.obj", "objects/storage/");
	mouseTail.LoadModel("objects/storage/mouse_tail.obj", "objects/storage/");

	roofModel.LoadModel("objects/town/roof.obj", "objects/town/");
	roofLightsA.LoadModel("objects/town/roof_lights_a.obj", "objects/town/");
	roofLightsB.LoadModel("objects/town/roof_lights_b.obj", "objects/town/");
	openBorderA.LoadModel("objects/town/open_border_a.obj", "objects/town/");
	openBorderB.LoadModel("objects/town/open_border_b.obj", "objects/town/");
	townModel.LoadModel("objects/town/town.obj", "objects/town/");
	townGlow.LoadModel("objects/town/town_glow.obj", "objects/town/");
	townHotel.LoadModel("objects/town/town_hotel.obj", "objects/town/");
	townCross.LoadModel("objects/town/town_cross.obj", "objects/town/");
	snowModel.LoadModel("objects/town/snow.obj", "objects/town/");

	poolRoom.LoadModel("objects/pool/pool_room.obj", "objects/pool/");
	poolGlow.LoadModel("objects/pool/pool_glow.obj", "objects/pool/");
	for (int i = 0; i < 16; i++)
		ballModels[i].LoadModel("objects/pool/ball_" + std::to_string(i) + ".obj", "objects/pool/");
	cueModel.LoadModel("objects/pool/cue.obj", "objects/pool/");
	dartModel.LoadModel("objects/pool/dart.obj", "objects/pool/");
	poolRerack();

	wcModel.LoadModel("objects/wc/wc.obj", "objects/wc/");
	wcGlowWomen.LoadModel("objects/wc/wc_glow_women.obj", "objects/wc/");
	wcGlowMen.LoadModel("objects/wc/wc_glow_men.obj", "objects/wc/");
	wcDoorWomen.LoadModel("objects/wc/wc_door_women.obj", "objects/wc/");
	wcDoorMen.LoadModel("objects/wc/wc_door_men.obj", "objects/wc/");
}

void initShaders() {
	myCustomShader.loadShader("shaders/shaderStart.vert", "shaders/shaderStart.frag");
	depthShader.loadShader("shaders/shadow.vert", "shaders/shadow.frag");
	skyboxShader.loadShader("shaders/skybox.vert", "shaders/skybox.frag");
}


void initShadowMap() {
	glGenFramebuffers(1, &shadowFBO);
	glGenTextures(1, &depthMapTexture);
	glBindTexture(GL_TEXTURE_2D, depthMapTexture);
	glTexImage2D(GL_TEXTURE_2D, 0, GL_DEPTH_COMPONENT, SHADOW_SIZE, SHADOW_SIZE, 0, GL_DEPTH_COMPONENT, GL_FLOAT, NULL);
	glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
	glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
	
	glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_BORDER);
	glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_BORDER);
	float border[] = { 1.0f, 1.0f, 1.0f, 1.0f };
	glTexParameterfv(GL_TEXTURE_2D, GL_TEXTURE_BORDER_COLOR, border);

	glBindFramebuffer(GL_FRAMEBUFFER, shadowFBO);
	glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, depthMapTexture, 0);
	glDrawBuffer(GL_NONE);
	glReadBuffer(GL_NONE);
	glBindFramebuffer(GL_FRAMEBUFFER, 0);

	depthModelLoc = glGetUniformLocation(depthShader.shaderProgram, "model");
	depthLightSpaceLoc = glGetUniformLocation(depthShader.shaderProgram, "lightSpaceTrMatrix");
}

// Cerul: 36 de varfuri ale unui cub (de la -1 la 1) + cubemap din 6 imagini PNG.
void initSkybox() {
	float v[] = {
		-1, 1,-1, -1,-1,-1,  1,-1,-1,  1,-1,-1,  1, 1,-1, -1, 1,-1,
		-1,-1, 1, -1,-1,-1, -1, 1,-1, -1, 1,-1, -1, 1, 1, -1,-1, 1,
		 1,-1,-1,  1,-1, 1,  1, 1, 1,  1, 1, 1,  1, 1,-1,  1,-1,-1,
		-1,-1, 1, -1, 1, 1,  1, 1, 1,  1, 1, 1,  1,-1, 1, -1,-1, 1,
		-1, 1,-1,  1, 1,-1,  1, 1, 1,  1, 1, 1, -1, 1, 1, -1, 1,-1,
		-1,-1,-1, -1,-1, 1,  1,-1,-1,  1,-1,-1, -1,-1, 1,  1,-1, 1 };
	glGenVertexArrays(1, &skyboxVAO);
	glGenBuffers(1, &skyboxVBO);
	glBindVertexArray(skyboxVAO);
	glBindBuffer(GL_ARRAY_BUFFER, skyboxVBO);
	glBufferData(GL_ARRAY_BUFFER, sizeof(v), v, GL_STATIC_DRAW);
	glEnableVertexAttribArray(0);
	glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 3 * sizeof(float), (void*)0);
	glBindVertexArray(0);

	const char* faces[6] = { "px", "nx", "py", "ny", "pz", "nz" };
	glGenTextures(1, &skyboxTexture);
	glBindTexture(GL_TEXTURE_CUBE_MAP, skyboxTexture);
	for (int i = 0; i < 6; i++) {
		std::string path = std::string("objects/town/sky_") + faces[i] + ".png";
		int w, h, n;
		unsigned char* data = stbi_load(path.c_str(), &w, &h, &n, 3);
		if (!data) { printf("Nu pot incarca %s\n", path.c_str()); continue; }
		glTexImage2D(GL_TEXTURE_CUBE_MAP_POSITIVE_X + i, 0, GL_RGB, w, h, 0, GL_RGB, GL_UNSIGNED_BYTE, data);
		stbi_image_free(data);
	}
	glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
	glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
	glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
	glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
	glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_WRAP_R, GL_CLAMP_TO_EDGE);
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
	numSpotLightsLoc = glGetUniformLocation(myCustomShader.shaderProgram, "numSpotLights");
	spotPosEyeLoc    = glGetUniformLocation(myCustomShader.shaderProgram, "spotPosEye");
	spotDirEyeLoc    = glGetUniformLocation(myCustomShader.shaderProgram, "spotDirEye");
	spotColorLoc     = glGetUniformLocation(myCustomShader.shaderProgram, "spotColor");
	spotCutoffLoc    = glGetUniformLocation(myCustomShader.shaderProgram, "spotCutoff");
	specularStrengthLoc = glGetUniformLocation(myCustomShader.shaderProgram, "specularStrength");
	glUniform1f(specularStrengthLoc, 0.3f);
	emissiveLoc = glGetUniformLocation(myCustomShader.shaderProgram, "emissive");
	clipPlaneLoc = glGetUniformLocation(myCustomShader.shaderProgram, "clipPlaneEye");
	glUniform1f(emissiveLoc, 0.0f);

	alphaLoc = glGetUniformLocation(myCustomShader.shaderProgram, "alpha");
	glUniform1f(alphaLoc, 1.0f);   // implicit totul e opac

	projection = glm::perspective(glm::radians(55.0f),
		(float)retina_width / (float)retina_height, 0.1f, 200.0f);
	glUniformMatrix4fv(projectionLoc, 1, GL_FALSE, glm::value_ptr(projection));

	glUniform3fv(lightColorLoc, 1, glm::value_ptr(lightColor));
	glUniform3fv(ambientColorLoc, 1, glm::value_ptr(ambientColor));

	fogDensityLoc  = glGetUniformLocation(myCustomShader.shaderProgram, "fogDensity");
	fogColorLoc    = glGetUniformLocation(myCustomShader.shaderProgram, "fogColor");
	flatShadingLoc = glGetUniformLocation(myCustomShader.shaderProgram, "flatShading");
	shadowsOnLoc   = glGetUniformLocation(myCustomShader.shaderProgram, "shadowsOn");
	lightSpaceLoc  = glGetUniformLocation(myCustomShader.shaderProgram, "lightSpaceTrMatrix");
	shadowMapLoc   = glGetUniformLocation(myCustomShader.shaderProgram, "shadowMap");
	glUniform3fv(fogColorLoc, 1, glm::value_ptr(FOG_COLOR));
	glUniform1i(shadowMapLoc, 3);            // harta de umbre sta pe unitatea de textura 3

	skyboxShader.useShaderProgram();
	glUniform1i(glGetUniformLocation(skyboxShader.shaderProgram, "skybox"), 0);
	glUniform3fv(glGetUniformLocation(skyboxShader.shaderProgram, "fogColor"), 1, glm::value_ptr(FOG_COLOR));
	myCustomShader.useShaderProgram();
}

void initLights() {
	// Luna: vine din fata cladirii (dinspre strada, +z) si de sus (+y)
	lightDir   = glm::normalize(glm::vec3(0.3f, 0.7f, 1.0f));
	lightColor = glm::vec3(0.22f, 0.26f, 0.42f);

	// Lumina ambientala: foarte putina, barul e intunecat
	ambientColor = glm::vec3(0.03f, 0.03f, 0.045f);

	// Culori si atenuari (Kc, Kl, Kq din tabelul din laboratorul 8)
	glm::vec3 warmBulb(1.5f, 1.08f, 0.63f);         // bec cald, incandescent
	glm::vec3 streetLamp(2.0f, 1.1f, 0.5f);         // felinar portocaliu
	glm::vec3 attenShort(1.0f, 0.35f, 0.44f);
	glm::vec3 attenLong(1.0f, 0.14f, 0.07f); 

	// 3 becuri deasupra bratului lung al tejghelei
	pointLights.push_back({ glm::vec3(2.5f, 2.6f, -8.85f), warmBulb, attenShort });
	pointLights.push_back({ glm::vec3(5.0f, 2.6f, -8.85f), warmBulb, attenShort });
	pointLights.push_back({ glm::vec3(7.5f, 2.6f, -8.85f), warmBulb, attenShort });

	// cate un bec deasupra fiecarei mese de separeu
	pointLights.push_back({ glm::vec3(11.39f, 2.2f, -0.83f), warmBulb, attenShort });
	pointLights.push_back({ glm::vec3(13.61f, 2.2f, -0.83f), warmBulb, attenShort });
	pointLights.push_back({ glm::vec3(15.25f, 2.2f, -3.20f), warmBulb, attenShort });
	pointLights.push_back({ glm::vec3(15.25f, 2.2f, -5.42f), warmBulb, attenShort });

	// felinarul de pe trotuar, in fata barului
	pointLights.push_back({ glm::vec3(16.25f, 6.70f, 3.35f), streetLamp, attenLong });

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

	// lustra ventilatorului: 2 becuri din 3 merg, deci o lumina calda, nu prea puternica
	pointLights.push_back({ fanPosition + glm::vec3(0.0f, -0.85f, 0.0f),
		glm::vec3(0.95f, 0.68f, 0.40f), attenShort });

	// becul din frigider: lumina rece, care scade repede cu distanta (iese doar prin geam)
	pointLights.push_back({ glm::vec3(1.6f, 1.2f, -10.62f), fridgeLightBase, glm::vec3(1.0f, 1.2f, 2.5f) });
	fridgeLightIndex = (int)pointLights.size() - 1;

	// becul din frigiderul Coca-Cola
	pointLights.push_back({ glm::vec3(0.86f, 1.2f, -10.62f), cokeLightBase, glm::vec3(1.0f, 1.2f, 2.5f) });
	cokeLightIndex = (int)pointLights.size() - 1;

	// beculetele bradului
	pointLights.push_back({ TREE_LIGHT_POS, treeLightBase, attenShort });
	treeLightIndex = (int)pointLights.size() - 1;

	// Lounge-ul: lampa de podea, tonomatul (pulseaza)
	// si cele 3 lumanari (palpaie). Atenuare mare -> lumina ramane in jurul lor.
	glm::vec3 attenCandle(1.0f, 1.4f, 3.0f);
	pointLights.push_back({ glm::vec3(23.45f, 1.56f, -4.67f), glm::vec3(0.75f, 0.55f, 0.30f), glm::vec3(1.0f, 0.7f, 1.2f) });
	pointLights.push_back({ glm::vec3(22.55f, 1.10f, -5.13f), jukeLightBase, glm::vec3(1.0f, 0.9f, 1.6f) });
	jukeLightIndex = (int)pointLights.size() - 1;
	firstCandleIndex = (int)pointLights.size();
	for (glm::vec3 f : { glm::vec3(22.20f, 0.82f, -3.30f), glm::vec3(18.75f, 1.15f, -0.80f), glm::vec3(21.60f, 1.15f, -0.80f) })
		pointLights.push_back({ f, candleLightBase, attenCandle });

	// Bucataria: doua neoane agatate de tavan (al doilea e stricat si palpaie) si
	// lumina albastra a flacarilor de pe aragaz
	pointLights.push_back({ glm::vec3(2.0f, 3.0f, -12.3f), neonKitchenBase, glm::vec3(1.0f, 0.35f, 0.30f) });
	pointLights.push_back({ glm::vec3(4.1f, 3.0f, -14.0f), neonKitchenBase, glm::vec3(1.0f, 0.35f, 0.30f) });
	kitchenNeonBIndex = (int)pointLights.size() - 1;
	pointLights.push_back({ glm::vec3(1.45f, 1.05f, -15.45f), flameLightBase, glm::vec3(1.0f, 1.5f, 3.0f) });
	flameLightIndex = (int)pointLights.size() - 1;

	// Orasul: celelalte felinare, firmele aprinse si becul de la usa barului
	for (glm::vec3 p : { glm::vec3(-22.0f, 6.7f, 3.35f), glm::vec3(30.0f, 6.7f, 3.35f), glm::vec3(52.0f, 6.7f, 3.35f),
	                     glm::vec3(-6.0f, 6.7f, 4.70f), glm::vec3(40.0f, 6.7f, 4.70f) })
		pointLights.push_back({ p, streetLamp, attenLong });
	pointLights.push_back({ glm::vec3(1.50f, 2.95f, 0.60f), glm::vec3(1.1f, 0.85f, 0.5f), attenShort });   // lampa de la usa
	pointLights.push_back({ glm::vec3(0.35f, 2.24f, 0.75f), barSignLightBase * 0.6f, attenShort });     // firma mica BAR, la colt
	barSignLightIndex = (int)pointLights.size() - 1;
	pointLights.push_back({ glm::vec3(1.50f, 2.47f, 0.45f), glm::vec3(0.9f, 0.12f, 0.10f), attenShort }); // LED-urile OPEN
	pointLights.push_back({ glm::vec3(-14.0f, 2.0f, 6.80f), glm::vec3(0.8f, 0.95f, 0.85f), attenShort });  // vitrina alimentarei
	pointLights.push_back({ glm::vec3(-0.60f, 3.6f, 6.40f), crossLightBase, attenShort });                 // crucea farmaciei
	crossLightIndex = (int)pointLights.size() - 1;
	pointLights.push_back({ glm::vec3(15.0f, 6.2f, 6.80f), hotelLightBase, attenShort });                  // firma HOTEL
	hotelLightIndex = (int)pointLights.size() - 1;

	// Antreul: candelabrul cu 5 lumanari (lumina calda, palpaie putin)
	pointLights.push_back({ glm::vec3(1.50f, 3.05f, -1.25f), glm::vec3(1.0f, 0.75f, 0.45f), attenShort });
	entranceLampIndex = (int)pointLights.size() - 1;

	// Sala mare: cele 3 lampi de deasupra tejghelei, neoanele "COLD BEER" si "LIVE MUSIC", pinball-ul
	for (float lx : { 2.6f, 5.0f, 7.4f })
		pointLights.push_back({ glm::vec3(lx, 2.55f, -8.85f), glm::vec3(1.0f, 0.78f, 0.45f), attenShort });
	pointLights.push_back({ glm::vec3(0.55f, 3.00f, -4.20f), glm::vec3(1.0f, 0.60f, 0.20f), attenShort });
	pointLights.push_back({ glm::vec3(8.68f, 2.80f, -0.60f), glm::vec3(1.0f, 0.25f, 0.55f), attenShort });
	pointLights.push_back({ glm::vec3(1.00f, 1.60f, -6.85f), glm::vec3(0.6f, 0.4f, 0.8f), attenShort });
	pinballLightIndex = (int)pointLights.size() - 1;

	// Magazia: un singur bec gol, cald, care se leagana (pozitia lui se schimba in fiecare cadru)
	pointLights.push_back({ BULB_PIVOT - glm::vec3(0.0f, BULB_CORD, 0.0f), bulbLightBase, glm::vec3(1.0f, 0.45f, 0.35f) });
	bulbLightIndex = (int)pointLights.size() - 1;
	printf("Lumini punctiforme: %d (maxim %d)\n", (int)pointLights.size(), MAX_POINT_LIGHTS);

	// Sala de biliard e intunecata: lumina vine DOAR din lampi, ca niste conuri.
	// Cate un spot sub fiecare abajur (3 pe masa), indreptat in jos.
	const glm::vec3 lampWarm(0.95f, 0.82f, 0.60f);
	for (float tx : { 18.4f, 21.6f })
		for (float dz : { 0.8f, 0.0f, -0.8f })
			spotLights.push_back({ glm::vec3(tx, 1.58f, -9.0f + dz), glm::vec3(0.0f, -1.0f, 0.0f),
				lampWarm, cosf(glm::radians(28.0f)), cosf(glm::radians(48.0f)) });
	// spotul din tavan care bate pe tinta de darts
	glm::vec3 dartLamp(22.3f, 3.45f, -13.5f);
	spotLights.push_back({ dartLamp, glm::normalize(BOARD_FACE - dartLamp), glm::vec3(0.85f, 0.80f, 0.70f),
		cosf(glm::radians(14.0f)), cosf(glm::radians(24.0f)) });
	// lampile din hota bucatariei
	spotLights.push_back({ glm::vec3(2.0f, 2.38f, -15.10f), glm::vec3(0.0f, -1.0f, 0.0f), glm::vec3(0.90f, 0.75f, 0.50f),
		cosf(glm::radians(40.0f)), cosf(glm::radians(65.0f)) });
	// cele doua proiectoare de deasupra scenei
	spotLights.push_back({ glm::vec3(7.85f, 3.12f, -2.55f), glm::vec3(0.448f, -0.774f, 0.448f), glm::vec3(1.0f, 0.70f, 0.40f),
		cosf(glm::radians(12.0f)), cosf(glm::radians(22.0f)) });
	spotLights.push_back({ glm::vec3(9.55f, 3.12f, -2.55f), glm::vec3(-0.448f, -0.774f, 0.448f), glm::vec3(0.55f, 0.45f, 1.0f),
		cosf(glm::radians(12.0f)), cosf(glm::radians(22.0f)) });
}

// Beculetele bradului: doua seturi care se aprind pe rand (ciclu de 2 secunde, cu
// trecere lina), iar lumina punctiforma pulseaza usor odata cu ele.
void updateTree() {
	float t = (float)glfwGetTime();
	float s = 0.5f + 0.5f * sinf(t * 3.14159f);
	treeA = glm::smoothstep(0.2f, 0.8f, s);
	treeB = 1.0f - treeA;
	float flicker = 0.92f + 0.08f * sinf(t * 13.0f) * sinf(t * 7.0f);
	pointLights[treeLightIndex].color = treeLightBase * flicker * (0.8f + 0.2f * fabsf(treeA - treeB));
}

// Frigiderul Coca-Cola: usa + sticla care zboara in mana / inapoi
void updateCokeFridge(const glm::mat4& sceneMatrix) {
	float target = cokeOpen ? COKE_OPEN_ANGLE : 0.0f;
	cokeDoorAngle += (target - cokeDoorAngle) * glm::min(1.0f, 4.0f * deltaTime);
	float open = cokeDoorAngle / COKE_OPEN_ANGLE;
	pointLights[cokeLightIndex].color = cokeLightBase * (0.7f + 0.6f * open);

	// camera, adusa in coordonatele barului
	camScenePos = glm::vec3(glm::inverse(sceneMatrix) * glm::vec4(myCamera.getPosition(), 1.0f));

	if (heldSlot < 0) return;
	if (returning) {
		grabT -= deltaTime / GRAB_TIME;
		if (grabT <= 0.0f) { 
			drinkSlots[heldSlot].taken = false;
			heldSlot = -1;
			returning = false;
			grabT = 0.0f;
		}
	} else {
		grabT = glm::min(1.0f, grabT + deltaTime / GRAB_TIME);
	}
}

// Usa frigiderului: unghiul se apropie de tinta, cand e deschisa, iese mai multa lumina
void updateFridge() {
	float target = fridgeOpen ? FRIDGE_OPEN_ANGLE : 0.0f;
	fridgeDoorAngle += (target - fridgeDoorAngle) * glm::min(1.0f, 4.0f * deltaTime);
	float open = fridgeDoorAngle / FRIDGE_OPEN_ANGLE;
	pointLights[fridgeLightIndex].color = fridgeLightBase * (0.7f + 0.6f * open);
}

// Ventilatorul: viteza se apropie lin de tinta (inertie), unghiul creste cu viteza
void updateFan() {
	float target = fanOn ? FAN_MAX_SPEED : 0.0f;
	fanSpeed += (target - fanSpeed) * glm::min(1.0f, FAN_INERTIA * deltaTime);
	fanAngle = fmod(fanAngle + fanSpeed * deltaTime, 360.0f);
}

void drawObject(gps::Model3D& object, const glm::mat4& modelMatrix, gps::Shader& shader);
glm::mat4 placeInBar(const glm::mat4& sceneMatrix, const glm::vec3& position, float angleDeg) {
	glm::mat4 m = glm::translate(sceneMatrix, position);
	return glm::rotate(m, glm::radians(angleDeg), glm::vec3(0.0f, 1.0f, 0.0f));
}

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
	if (shadowPass) {
		glUniformMatrix4fv(depthModelLoc, 1, GL_FALSE, glm::value_ptr(modelMatrix));
		object.Draw(depthShader);
		return;
	}
	glUniformMatrix4fv(modelLoc, 1, GL_FALSE, glm::value_ptr(modelMatrix));

	normalMatrix = glm::mat3(glm::inverseTranspose(view * modelMatrix));
	glUniformMatrix3fv(normalMatrixLoc, 1, GL_FALSE, glm::value_ptr(normalMatrix));

	object.Draw(shader);
}


glm::mat4 rotateAround(const glm::mat4& parent, const glm::vec3& pivot, float angleDeg, const glm::vec3& axis) {
	glm::mat4 m = glm::translate(parent, pivot);
	m = glm::rotate(m, glm::radians(angleDeg), axis);
	return glm::translate(m, -pivot);
}

void updateSanta() {
	float t = fmodf((float)glfwGetTime() - santaPhase + 90.0f, 9.0f);
	float up;
	if (t < 1.2f)      up = glm::smoothstep(0.0f, 1.2f, t);
	else if (t < 3.2f) up = 1.0f;
	else if (t < 4.4f) up = 1.0f - glm::smoothstep(3.2f, 4.4f, t);
	else               up = 0.0f;
	float cheer = (t > 1.2f && t < 3.2f) ? sinf((t - 1.2f) * 9.0f) * 6.0f : 0.0f;
	santaShoulderAngle = -80.0f * up + cheer * 0.5f;
	santaElbowAngle = -10.0f * up - cheer;
	santaMugTilt = -(santaShoulderAngle + santaElbowAngle);
}

void drawSanta(const glm::mat4& sceneMatrix) {
	glm::mat4 santaMatrix = glm::translate(sceneMatrix, santaPosition);
	santaMatrix = glm::rotate(santaMatrix, glm::radians(santaAngle), glm::vec3(0.0f, 1.0f, 0.0f));

	glUniform1f(specularStrengthLoc, 0.04f);
	drawObject(santaModel, santaMatrix, myCustomShader);

	const glm::vec3 X(1.0f, 0.0f, 0.0f);
	glm::mat4 upperArm = rotateAround(santaMatrix, SANTA_SHOULDER, santaShoulderAngle, X);
	glm::mat4 forearm = rotateAround(upperArm, SANTA_ELBOW, santaElbowAngle, X);
	glm::mat4 mug = rotateAround(forearm, SANTA_MUG, santaMugTilt, X);
	drawObject(santaUpperArm, upperArm, myCustomShader);
	drawObject(santaForearm, forearm, myCustomShader);
	drawObject(santaMug, mug, myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);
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

void drawFan(const glm::mat4& sceneMatrix) {
	glm::mat4 base = placeInBar(sceneMatrix, fanPosition, 0.0f);
	drawObject(fanBody, base, myCustomShader);

	glUniform1f(emissiveLoc, 0.9f);
	drawObject(fanGlow, base, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);

	float a = glm::radians(fanAngle);
	float wobble = glm::radians(1.5f) * (fanSpeed / FAN_MAX_SPEED);
	glm::mat4 rotor = glm::translate(base, glm::vec3(0.0f, -FAN_ROTOR_DROP, 0.0f));
	rotor = glm::rotate(rotor, wobble, glm::vec3(cos(a), 0.0f, sin(a)));
	rotor = glm::rotate(rotor, a, glm::vec3(0.0f, 1.0f, 0.0f));
	drawObject(fanRotor, rotor, myCustomShader);
}

void drawShelvesAndFridge(const glm::mat4& sceneMatrix) {
	glUniform1f(specularStrengthLoc, 0.6f);              // sticla lucioasa
	drawObject(shelfBottles, sceneMatrix, myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);
	drawObject(fridgeModel, sceneMatrix, myCustomShader);
	drawObject(fridgeDoor, placeInBar(sceneMatrix, fridgeHinge, fridgeDoorAngle), myCustomShader);

	glUniform1f(emissiveLoc, 0.55f);                     // interiorul alb + reclama "lumineaza"
	drawObject(fridgeGlow, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);
}

// Halba: cat timp torni, nivelul creste; cand bei, scade. Manerul se trage cat timp curge.
void updateBeerTap() {
	if (beerState == BEER_POURING) {
		beerFill += deltaTime / POUR_TIME;
		if (beerFill >= 1.0f) { beerFill = 1.0f; beerState = BEER_IDLE; std::cout << "Halba e plina! (T = bei)" << std::endl; }
	} else if (beerState == BEER_DRINKING) {
		beerFill -= deltaTime / DRINK_TIME;
		if (beerFill <= 0.0f) { beerFill = 0.0f; beerState = BEER_IDLE; std::cout << "Gata berea. (T = inca una)" << std::endl; }
	}
	float target = (beerState == BEER_POURING) ? HANDLE_PULL_ANGLE : 0.0f;
	handleAngle += (target - handleAngle) * glm::min(1.0f, 10.0f * deltaTime);

	// halba: zboara spre mana (mugT -> 1) sau inapoi pe tava (mugT -> 0)
	if (mugHeld) {
		if (mugReturning) {
			mugT -= deltaTime / GRAB_TIME;
			if (mugT <= 0.0f) { mugT = 0.0f; mugHeld = false; mugReturning = false; }
		} else {
			mugT = glm::min(1.0f, mugT + deltaTime / GRAB_TIME);
		}
	}
	float drinkTarget = (beerState == BEER_DRINKING) ? 1.0f : 0.0f;
	mugDrink += (drinkTarget - mugDrink) * glm::min(1.0f, 5.0f * deltaTime);
}

void drawCounter(const glm::mat4& sceneMatrix) {
	drawObject(counterProps, sceneMatrix, myCustomShader);

	// manerul: rotit in jurul axei X, in pivotul lui
	glm::mat4 handle = glm::translate(sceneMatrix, TAP_PIVOT);
	handle = glm::rotate(handle, glm::radians(handleAngle), glm::vec3(1.0f, 0.0f, 0.0f));
	drawObject(tapHandle, handle, myCustomShader);

	glUniform1f(specularStrengthLoc, 0.5f);
	if (beerFill > 0.005f && !mugHeld) {
		// berea: acelasi cilindru, SCALAT pe Y cu nivelul (originea e la fund, deci creste in sus)
		glm::mat4 beer = glm::translate(sceneMatrix, BEER_BASE);
		drawObject(tapBeer, glm::scale(beer, glm::vec3(1.0f, beerFill, 1.0f)), myCustomShader);
		// spuma: mutata deasupra berii; la inceput e subtire, apoi se ingroasa
		glm::mat4 foam = glm::translate(sceneMatrix, BEER_BASE + glm::vec3(0.0f, beerFill * BEER_HEIGHT, 0.0f));
		drawObject(tapFoam, glm::scale(foam, glm::vec3(1.0f, glm::min(1.0f, beerFill * 3.0f), 1.0f)), myCustomShader);
	}
	if (beerState == BEER_POURING) {
		float length = SPOUT_TIP.y - (BEER_BASE.y + beerFill * BEER_HEIGHT);
		glm::mat4 stream = glm::translate(sceneMatrix, SPOUT_TIP);
		drawObject(tapStream, glm::scale(stream, glm::vec3(1.0f, length, 1.0f)), myCustomShader);
	}
	glUniform1f(specularStrengthLoc, 0.3f);
}

void drawCokeFridge(const glm::mat4& sceneMatrix) {
	drawObject(cokeFridge, sceneMatrix, myCustomShader);
	drawObject(cokeFridgeDoor, placeInBar(sceneMatrix, cokeHinge, cokeDoorAngle), myCustomShader);
	glUniform1f(emissiveLoc, 0.55f);
	drawObject(cokeFridgeGlow, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);

	int next = (cokeOpen && heldSlot < 0) ? nextSlotOfType(selectedDrink) : -1;
	glUniform1f(specularStrengthLoc, 0.6f);
	for (int i = 0; i < (int)drinkSlots.size(); i++) {
		if (drinkSlots[i].taken) continue;
		if (i == next)
			glUniform1f(emissiveLoc, 0.25f + 0.2f * sin((float)glfwGetTime() * 6.0f));
		drawObject(drinkModels[drinkSlots[i].type], glm::translate(sceneMatrix, drinkSlots[i].pos), myCustomShader);
		if (i == next)
			glUniform1f(emissiveLoc, 0.0f);
	}
	glUniform1f(specularStrengthLoc, 0.3f);
}

void drawHeldDrink(const glm::mat4& sceneMatrix) {
	if (heldSlot < 0) return;
	const DrinkSlot& slot = drinkSlots[heldSlot];
	float s = glm::smoothstep(0.0f, 1.0f, grabT);

	glm::mat4 slotEye = view * glm::translate(sceneMatrix, slot.pos);
	glm::vec3 p = glm::mix(glm::vec3(slotEye[3]), HAND_POS, s);

	glm::quat q0 = glm::quat_cast(glm::mat3(slotEye) / sceneScale);
	glm::quat q1 = glm::angleAxis(glm::radians(-12.0f), glm::vec3(0.0f, 0.0f, 1.0f)) *
	               glm::angleAxis(glm::radians(8.0f), glm::vec3(1.0f, 0.0f, 0.0f));
	glm::quat q = glm::slerp(q0, q1, s);
	float scale = glm::mix(sceneScale, 1.0f, s);

	glm::mat4 eyeModel = glm::translate(glm::mat4(1.0f), p) * glm::mat4_cast(q) *
	                     glm::scale(glm::mat4(1.0f), glm::vec3(scale));

	// cand e in mana, o desenam peste tot
	if (grabT >= 1.0f) glClear(GL_DEPTH_BUFFER_BIT);
	glUniform1f(specularStrengthLoc, 0.6f);
	drawObject(drinkModels[slot.type], glm::inverse(view) * eyeModel, myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);
}


void drawHeldMug(const glm::mat4& sceneMatrix) {
	if (!mugHeld) return;
	float s = glm::smoothstep(0.0f, 1.0f, mugT);
	float d = glm::smoothstep(0.0f, 1.0f, mugDrink);

	glm::mat4 baseEye = view * glm::translate(sceneMatrix, MUG_BASE);
	glm::vec3 hand = glm::mix(HAND_MUG, MOUTH_MUG, d);
	glm::vec3 p = glm::mix(glm::vec3(baseEye[3]), hand, s);
	glm::quat q0 = glm::quat_cast(glm::mat3(baseEye) / sceneScale);
	glm::quat q1 = glm::angleAxis(glm::radians(-150.0f), glm::vec3(0.0f, 1.0f, 0.0f)); 
	glm::quat q = glm::angleAxis(glm::radians(40.0f * d), glm::vec3(1.0f, 0.0f, 0.0f)) * glm::slerp(q0, q1, s);
	float scale = glm::mix(sceneScale, 1.0f, s);
	glm::mat4 eyeModel = glm::translate(glm::mat4(1.0f), p) * glm::mat4_cast(q) * glm::scale(glm::mat4(1.0f), glm::vec3(scale));
	glm::mat4 mug = glm::inverse(view) * eyeModel;

	if (mugT >= 1.0f) glClear(GL_DEPTH_BUFFER_BIT);
	glUniform1f(specularStrengthLoc, 0.5f);
	if (beerFill > 0.005f) {
		glm::mat4 beer = glm::translate(mug, glm::vec3(0.0f, BEER_BASE.y - MUG_BASE.y, 0.0f));
		drawObject(tapBeer, glm::scale(beer, glm::vec3(1.0f, beerFill, 1.0f)), myCustomShader);
		glm::mat4 foam = glm::translate(beer, glm::vec3(0.0f, beerFill * BEER_HEIGHT, 0.0f));
		drawObject(tapFoam, glm::scale(foam, glm::vec3(1.0f, glm::min(1.0f, beerFill * 3.0f), 1.0f)), myCustomShader);
	}

	glEnable(GL_BLEND);
	glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
	glDepthMask(GL_FALSE);
	glUniform1f(alphaLoc, 0.25f);
	glUniform1f(specularStrengthLoc, 0.9f);
	drawObject(tapMug, mug, myCustomShader);
	glUniform1f(alphaLoc, 1.0f);
	glDepthMask(GL_TRUE);
	glDisable(GL_BLEND);
	glUniform1f(specularStrengthLoc, 0.3f);
}

void drawPhoneBooth(const glm::mat4& sceneMatrix) {
	glUniform1f(specularStrengthLoc, 0.45f);
	drawObject(phoneBooth, sceneMatrix, myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);

	
	glUniform1f(emissiveLoc, 0.7f);
	drawObject(phoneBoothGlow, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);

	drawObject(coatsModel, sceneMatrix, myCustomShader); 
}

void updateLounge() {
	float t = (float)glfwGetTime();
	if (jukeboxOn) {
		recordAngle = fmodf(recordAngle + 270.0f * deltaTime, 360.0f);
		jukeA = 0.55f + 0.45f * sinf(t * 2.0f);
		jukeB = 0.55f + 0.45f * sinf(t * 2.0f + 3.14159f);
	} else {
		jukeA = jukeB = 0.0f;
	}
	pointLights[jukeLightIndex].color = jukeLightBase * (0.5f * (jukeA + jukeB));
	for (int i = 0; i < 3; i++) {
		float ph = i * 1.7f;
		float fl = 0.8f + 0.12f * sinf(t * 9.0f + ph) + 0.08f * sinf(t * 23.0f + 2.0f * ph);
		pointLights[firstCandleIndex + i].color = candleLightBase * fl;
	}
}

void drawLounge(const glm::mat4& sceneMatrix) {
	drawObject(lounge, sceneMatrix, myCustomShader);

	glUniform1f(emissiveLoc, 0.8f);
	drawObject(loungeGlow, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.1f + 0.9f * jukeA);
	drawObject(jukeGlowA, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.1f + 0.9f * jukeB);
	drawObject(jukeGlowB, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);

	
	glm::mat4 rec = glm::translate(sceneMatrix, RECORD_POS);
	rec = glm::rotate(rec, glm::radians(-recordAngle), glm::vec3(0.0f, 0.0f, 1.0f));
	glUniform1f(specularStrengthLoc, 0.8f);           
	drawObject(jukeRecord, rec, myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);
}

float rand01() { return (float)rand() / (float)RAND_MAX; }

void emitParticle(glm::vec3 origin, float spread, float grey, float speed,
                  float sizeMul = 1.0f, float grow = 0.10f, float lifeMul = 1.0f, float ceiling = 2.30f) {
	Particle p;
	p.pos = origin + glm::vec3((rand01() - 0.5f) * spread, 0.0f, (rand01() - 0.5f) * spread);
	p.vel = glm::vec3((rand01() - 0.5f) * 0.08f, speed * (0.8f + 0.4f * rand01()), (rand01() - 0.5f) * 0.08f);
	p.age = 0.0f;
	p.life = (2.2f + 1.2f * rand01()) * lifeMul;
	p.size = (0.04f + 0.03f * rand01()) * sizeMul;
	p.grey = grey;
	p.grow = grow;
	p.ceiling = ceiling;
	particles.push_back(p);
}

void updateKitchen() {
	float t = (float)glfwGetTime();
	float dt = glm::min(deltaTime, 0.05f);

	
	stoveHeat += ((stoveOn ? 1.0f : 0.0f) - stoveHeat) * glm::min(1.0f, 0.8f * dt);
	kfanAngle = fmodf(kfanAngle + 540.0f * dt, 360.0f);
	float boil = glm::smoothstep(0.6f, 1.0f, stoveHeat);
	float kick = glm::max(0.0f, sinf(t * 17.0f) * sinf(t * 5.3f));
	lidLift = boil * 0.006f * kick;
	lidTilt = boil * 3.0f * kick * sinf(t * 2.1f);

	steamTimer += dt * 14.0f * boil;
	while (steamTimer > 1.0f) { steamTimer -= 1.0f; emitParticle(LID_POS + glm::vec3(0.0f, 0.03f, 0.0f), 0.30f, 1.0f, 0.35f); }
	smokeTimer += dt * 8.0f * stoveHeat;
	while (smokeTimer > 1.0f) { smokeTimer -= 1.0f; emitParticle(SMOKE_POS, 0.50f, 0.55f, 0.22f); }

	for (Particle& p : particles) {
		p.age += dt;
		p.vel *= (1.0f - 0.35f * dt);
		p.vel.x += 0.05f * sinf(t * 1.3f + p.pos.y * 4.0f) * dt;
		p.pos += p.vel * dt;
		p.size += p.grow * dt;
		if (p.pos.y > p.ceiling) p.vel.y *= 0.5f;
		if (p.ceiling > 50.0f) p.vel.x += 0.25f * dt;
	}
	particles.erase(std::remove_if(particles.begin(), particles.end(),
		[](const Particle& p) { return p.age > p.life; }), particles.end());

	neonB = brokenNeon(t + 3.1f);
	pointLights[kitchenNeonBIndex].color = neonKitchenBase * neonB;
	float flick = 0.85f + 0.15f * sinf(t * 31.0f) * sinf(t * 13.0f);
	pointLights[flameLightIndex].color = flameLightBase * stoveHeat * flick;
}

void drawKitchen(const glm::mat4& sceneMatrix) {
	glUniform1f(specularStrengthLoc, 0.6f);              
	drawObject(kitchen, sceneMatrix, myCustomShader);

	glm::mat4 lid = glm::translate(sceneMatrix, LID_POS + glm::vec3(0.0f, lidLift, 0.0f));
	lid = glm::rotate(lid, glm::radians(lidTilt), glm::vec3(1.0f, 0.0f, 0.0f));
	drawObject(potLid, lid, myCustomShader);

	glm::mat4 fan = glm::translate(sceneMatrix, KFAN_POS);
	fan = glm::rotate(fan, glm::radians(kfanAngle), glm::vec3(1.0f, 0.0f, 0.0f));
	drawObject(kfanBlades, fan, myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);

	glUniform1f(emissiveLoc, 0.9f);
	drawObject(kitchenGlow, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.9f * neonB);
	drawObject(kitchenNeonB, sceneMatrix, myCustomShader);
	if (stoveHeat > 0.05f) {
		float flick = 0.8f + 0.2f * sinf((float)glfwGetTime() * 29.0f);
		glUniform1f(emissiveLoc, stoveHeat * flick);
		drawObject(burnerFlames, sceneMatrix, myCustomShader);
	}
	glUniform1f(emissiveLoc, 0.0f);
}

// Particulele sunt semi-transparente: le desenam la sfarsit, SORTATE de la cea mai
// indepartata la cea mai apropiata de camera (altfel amestecul de culori iese gresit).
void drawParticles(const glm::mat4& sceneMatrix) {
	if (particles.empty()) return;
	glm::mat4 sceneToEye = view * sceneMatrix;
	std::vector<std::pair<float, int>> order;
	for (int i = 0; i < (int)particles.size(); i++) {
		float z = (sceneToEye * glm::vec4(particles[i].pos, 1.0f)).z; 
		order.push_back({ z, i });
	}
	std::sort(order.begin(), order.end());           

	glEnable(GL_BLEND);
	glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
	glDepthMask(GL_FALSE);
	glUniform1f(specularStrengthLoc, 0.0f);
	for (auto& o : order) {
		const Particle& p = particles[o.second];
		float k = p.age / p.life;
		float a = glm::smoothstep(0.0f, 0.15f, k) * (1.0f - k); 
		glUniform1f(alphaLoc, 0.22f * a);
		glUniform1f(emissiveLoc, 0.35f * p.grey);
		glm::mat4 m = glm::translate(sceneMatrix, p.pos);
		m = glm::scale(m, glm::vec3(p.size));
		drawObject(steamModel, m, myCustomShader);
	}
	glUniform1f(emissiveLoc, 0.0f);
	glUniform1f(specularStrengthLoc, 0.3f);
	glUniform1f(alphaLoc, 1.0f);
	glDepthMask(GL_TRUE);
	glDisable(GL_BLEND);
}

// Becul e un PENDUL: unghiul variaza cu sinus in timp. Lumina se muta odata cu el
void updateStorage() {
	float t = (float)glfwGetTime();
	float dt = glm::min(deltaTime, 0.05f);
	bulbSwing = 7.0f * sinf(t * 1.6f);
	glm::mat4 r = glm::rotate(glm::mat4(1.0f), glm::radians(bulbSwing), glm::vec3(1.0f, 0.0f, 0.0f));
	pointLights[bulbLightIndex].position = BULB_PIVOT + glm::vec3(r * glm::vec4(0.0f, -BULB_CORD, 0.0f, 0.0f));

	// soricelul
	if (mouseWait > 0.0f) {          
		mouseWait -= dt;
		mouseMoving = false;
	} else {
		const MouseStop& target = mousePath[mouseNext];
		glm::vec2 d = target.p - mousePos;
		float dist = glm::length(d);
		float step = target.speed * dt;
		mouseHidden = false;
		mouseMoving = true;
		if (step >= dist) {              
			mousePos = target.p;
			mouseWait = target.wait;
			mouseNext = (mouseNext + 1) % MOUSE_STOPS;
			mouseHidden = (mouseNext == 1);     
		} else {
			mousePos += d / dist * step;       
			float targetYaw = glm::degrees(atan2f(-d.y, d.x));
			float diff = fmodf(targetYaw - mouseYaw + 540.0f, 360.0f) - 180.0f;
			mouseYaw += diff * glm::min(1.0f, 12.0f * dt);
		}
	}
}

void drawStorage(const glm::mat4& sceneMatrix) {
	drawObject(storage, sceneMatrix, myCustomShader);

	glm::mat4 bulb = glm::translate(sceneMatrix, BULB_PIVOT);
	bulb = glm::rotate(bulb, glm::radians(bulbSwing), glm::vec3(1.0f, 0.0f, 0.0f));
	drawObject(bulbCord, bulb, myCustomShader);
	glUniform1f(emissiveLoc, 1.0f);
	drawObject(bulbGlow, bulb, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);

	if (mouseHidden) return;
	if (shadowPass && mousePos.x > MOUSE_WALL_X - 0.2f) return;
	float t = (float)glfwGetTime();
	glm::mat4 body = glm::translate(sceneMatrix, glm::vec3(mousePos.x, 0.0f, mousePos.y));
	body = glm::rotate(body, glm::radians(mouseYaw), glm::vec3(0.0f, 1.0f, 0.0f));
	float wag;
	if (mouseMoving) {
		body = glm::translate(body, glm::vec3(0.0f, 0.006f * fabsf(sinf(t * 28.0f)), 0.0f));
		wag = 25.0f * sinf(t * 20.0f);
	} else {
		body = glm::rotate(body, glm::radians(5.0f * sinf(t * 14.0f)), glm::vec3(0.0f, 0.0f, 1.0f));
		wag = 15.0f * sinf(t * 3.0f);
	}
	
	if (!shadowPass) {
		glm::vec4 planeScene(-1.0f, 0.0f, 0.0f, MOUSE_WALL_X);
		glm::vec4 planeEye = glm::inverseTranspose(view * sceneMatrix) * planeScene;
		glUniform4fv(clipPlaneLoc, 1, glm::value_ptr(planeEye));
		glEnable(GL_CLIP_DISTANCE0);
	}
	drawObject(mouseBody, body, myCustomShader);
	
	glm::mat4 tail = glm::translate(body, MOUSE_TAIL_BASE);
	tail = glm::rotate(tail, glm::radians(wag), glm::vec3(0.0f, 1.0f, 0.0f));
	drawObject(mouseTail, tail, myCustomShader);
	glDisable(GL_CLIP_DISTANCE0);
}


void updateExterior() {
	float t = (float)glfwGetTime();
	float dt = glm::min(deltaTime, 0.05f);
	hotelNeon = brokenNeon(t + 1.7f);                   
	crossGlow = 0.35f + 0.65f * (0.5f + 0.5f * sinf(t * 2.5f));  
	float hum = 0.92f + 0.08f * sinf(t * 50.0f) * sinf(t * 3.0f);
	pointLights[hotelLightIndex].color = hotelLightBase * hotelNeon;
	pointLights[crossLightIndex].color = crossLightBase * crossGlow;
	pointLights[barSignLightIndex].color = barSignLightBase * 0.6f * hum;
	openChase = fmodf(t * 3.0f, 2.0f) < 1.0f ? 1.0f : 0.0f;  

	// fumul din cos: particule mai mari, care traiesc mai mult si sunt impinse de vant
	chimneyTimer += dt * 5.0f;
	while (chimneyTimer > 1.0f) {
		chimneyTimer -= 1.0f;
		emitParticle(CHIMNEY_POS, 0.25f, 0.45f, 0.6f, 4.0f, 0.35f, 2.2f, 100.0f);
	}
}

void drawExterior(const glm::mat4& sceneMatrix) {
	glUniform1f(specularStrengthLoc, 0.5f);             
	drawObject(roofModel, sceneMatrix, myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);
	drawObject(townModel, sceneMatrix, myCustomShader);

	// instalatia de pe streasina clipeste odata cu beculetele bradului
	glUniform1f(emissiveLoc, 0.15f + 0.85f * treeA);
	drawObject(roofLightsA, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.15f + 0.85f * treeB);
	drawObject(roofLightsB, sceneMatrix, myCustomShader);
	
	glUniform1f(emissiveLoc, 0.1f + 0.9f * openChase);
	drawObject(openBorderA, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 1.0f - 0.9f * openChase);
	drawObject(openBorderB, sceneMatrix, myCustomShader);

	glUniform1f(emissiveLoc, 0.9f);
	drawObject(townGlow, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, hotelNeon);
	drawObject(townHotel, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, crossGlow);
	drawObject(townCross, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);
}

void drawSnow(const glm::mat4& sceneMatrix) {
	if (!snowOn) return;
	float t = (float)glfwGetTime();
	float fall = fmodf(t * 1.1f, SNOW_HEIGHT);
	glm::vec3 sway(0.35f * sinf(t * 0.5f), 0.0f, 0.25f * sinf(t * 0.37f + 1.0f));
	glUniform1f(emissiveLoc, 0.55f);
	for (int k = 0; k < 2; k++) {
		glm::mat4 m = glm::translate(sceneMatrix, sway + glm::vec3(0.0f, -fall + k * SNOW_HEIGHT, 0.0f));
		drawObject(snowModel, m, myCustomShader);
	}
	glUniform1f(emissiveLoc, 0.0f);
}


void drawSkybox(const glm::mat4& sceneMatrix) {
	skyboxShader.useShaderProgram();
	glm::mat4 v = view * glm::mat4(glm::mat3(sceneMatrix) / sceneScale);
	glUniformMatrix4fv(glGetUniformLocation(skyboxShader.shaderProgram, "view"), 1, GL_FALSE, glm::value_ptr(v));
	glUniformMatrix4fv(glGetUniformLocation(skyboxShader.shaderProgram, "projection"), 1, GL_FALSE, glm::value_ptr(projection));
	glUniform1f(glGetUniformLocation(skyboxShader.shaderProgram, "fogDensity"), fogOn ? FOG_DENSITY : 0.0f);
	glDepthFunc(GL_LEQUAL);
	glDisable(GL_CULL_FACE);
	glActiveTexture(GL_TEXTURE0);
	glBindTexture(GL_TEXTURE_CUBE_MAP, skyboxTexture);
	glBindVertexArray(skyboxVAO);
	glDrawArrays(GL_TRIANGLES, 0, 36);
	glBindVertexArray(0);
	glEnable(GL_CULL_FACE);
	glDepthFunc(GL_LESS);
	myCustomShader.useShaderProgram();
}


glm::mat4 computeLightSpaceMatrix(const glm::mat4& sceneMatrix) {
	glm::vec3 dir = glm::normalize(glm::mat3(sceneMatrix) * lightDir);
	glm::vec3 center = glm::vec3(sceneMatrix * glm::vec4(12.0f, 0.0f, -2.0f, 1.0f));
	glm::mat4 lightView = glm::lookAt(center + dir * 70.0f * sceneScale, center, glm::vec3(0.0f, 1.0f, 0.0f));
	float r = 45.0f * sceneScale;            // zona mai mica => umbre mai fine
	glm::mat4 lightProj = glm::ortho(-r, r, -r, r, 1.0f, 160.0f * sceneScale);
	return lightProj * lightView;
}

void drawTree(const glm::mat4& sceneMatrix) {
	glUniform1f(specularStrengthLoc, 0.6f);           
	drawObject(treeModel, sceneMatrix, myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);

	glUniform1f(emissiveLoc, 0.15f + 0.85f * treeA);
	drawObject(treeLightsA, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.15f + 0.85f * treeB);
	drawObject(treeLightsB, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);
}

const glm::vec2 POCKETS[6] = {
	{ -HALF_W, -HALF_L }, { HALF_W, -HALF_L }, { -HALF_W, HALF_L }, { HALF_W, HALF_L },
	{ -HALF_W, 0.0f }, { HALF_W, 0.0f } };


void poolRerack() {
	const int order[15] = { 1, 9, 2, 10, 8, 3, 11, 4, 12, 5, 6, 13, 14, 7, 15 };
	const float d = 2.0f * BALL_R * 1.002f;            
	const float apexY = -HALF_L / 2.0f;            
	int k = 0;
	for (int row = 0; row < 5; row++)
		for (int i = 0; i <= row; i++) {
			Ball& b = balls[order[k++]];
			b.p = glm::vec2((i - row / 2.0f) * d, apexY - row * d * 0.8660254f); 
			b.p += glm::vec2((rand() % 100 - 50) * 1e-6f, 0.0f);            
		}
	balls[0].p = glm::vec2(0.0f, HALF_L / 2.0f); 
	for (Ball& b : balls) {
		b.v = glm::vec2(0.0f);
		b.q = glm::angleAxis(glm::radians((float)(rand() % 360)), glm::vec3(0.0f, 1.0f, 0.0f));
		b.pocketed = false;
		b.sink = 0.0f;
	}
	poolBroken = false;
	cueActive = false;
}

bool ballsMoving() {
	for (const Ball& b : balls)
		if ((!b.pocketed && glm::length(b.v) > 0.001f) || (b.pocketed && b.sink < 1.0f)) return true;
	return false;
}


void poolShot() {
	if (cueActive || ballsMoving()) return;
	if (balls[0].pocketed) {  
		balls[0].pocketed = false; balls[0].sink = 0.0f;
		balls[0].p = glm::vec2(0.0f, HALF_L / 2.0f);
	}
	glm::vec2 target;
	if (!poolBroken) {
		target = balls[1].p;
		cueSpeed = 6.5f;
		poolBroken = true;
	} else {
		int best = -1; float bestD = 1e9f;
		for (int i = 1; i < 16; i++)
			if (!balls[i].pocketed) {
				float dd = glm::length(balls[i].p - balls[0].p);
				if (dd < bestD) { bestD = dd; best = i; }
			}
		if (best < 0) { poolRerack(); return; }      
		target = balls[best].p;
		cueSpeed = 2.0f + (rand() % 100) / 100.0f * 1.5f;
	}
	glm::vec2 aim = glm::normalize(target - balls[0].p);
	float err = glm::radians((rand() % 100 - 50) / 50.0f * (poolBroken ? 3.0f : 0.5f));
	cueAim = glm::vec2(aim.x * cosf(err) - aim.y * sinf(err), aim.x * sinf(err) + aim.y * cosf(err));
	cueOrigin = balls[0].p;
	cueActive = true; cueStruck = false; cueT = 0.0f;
	printf("Biliard: lovitura cu %.1f m/s\n", cueSpeed);
}


void updatePool() {
	if (cueActive) {
		cueT += deltaTime;
		if (!cueStruck && cueT >= 0.75f) { 
			balls[0].v = cueAim * cueSpeed;
			cueStruck = true;
		}
		if (cueT > 1.6f) cueActive = false;
	}

	const int STEPS = 12;
	float dt = glm::min(deltaTime, 0.05f) / STEPS;
	for (int s = 0; s < STEPS; s++) {
		for (Ball& b : balls) {
			if (b.pocketed) continue;
			float speed = glm::length(b.v);
			if (speed < 1e-4f) { b.v = glm::vec2(0.0f); continue; }
			b.p += b.v * dt;
			// rostogolirea: unghi = distanta / raza, axa = up x v
			glm::vec3 axis = glm::vec3(b.v.y, 0.0f, -b.v.x) / speed;
			b.q = glm::angleAxis(speed * dt / BALL_R, axis) * b.q;
			// frecarea
			float newSpeed = glm::max(0.0f, speed - FRICTION * dt);
			b.v *= newSpeed / speed;

			// buzunarele
			for (const glm::vec2& pk : POCKETS) {
				if (glm::length(b.p - pk) < POCKET_R) {
					b.pocketed = true; b.sink = 0.0f; b.pocket = pk; b.v = glm::vec2(0.0f);
					break;
				}
			}
			if (b.pocketed) continue;

			// mantele (nu si in dreptul buzunarelor, acolo bila trece spre gaura)
			bool nearCorner = fabsf(b.p.y) > HALF_L - 0.09f;
			bool nearMiddle = fabsf(b.p.y) < 0.07f;
			if (!nearCorner && !nearMiddle) {
				if (b.p.x > HALF_W - BALL_R) { b.p.x = HALF_W - BALL_R; b.v.x = -fabsf(b.v.x) * E_CUSHION; }
				if (b.p.x < -HALF_W + BALL_R) { b.p.x = -HALF_W + BALL_R; b.v.x = fabsf(b.v.x) * E_CUSHION; }
			}
			if (fabsf(b.p.x) < HALF_W - 0.09f) {
				if (b.p.y > HALF_L - BALL_R) { b.p.y = HALF_L - BALL_R; b.v.y = -fabsf(b.v.y) * E_CUSHION; }
				if (b.p.y < -HALF_L + BALL_R) { b.p.y = -HALF_L + BALL_R; b.v.y = fabsf(b.v.y) * E_CUSHION; }
			}
			
			if (fabsf(b.p.x) > HALF_W + 0.04f || fabsf(b.p.y) > HALF_L + 0.04f) {
				int best = 0;
				for (int k = 1; k < 6; k++)
					if (glm::length(b.p - POCKETS[k]) < glm::length(b.p - POCKETS[best])) best = k;
				b.pocketed = true; b.sink = 0.0f; b.pocket = POCKETS[best]; b.v = glm::vec2(0.0f);
			}
		}
		// ciocnirile intre bile
		for (int i = 0; i < 16; i++) {
			if (balls[i].pocketed) continue;
			for (int j = i + 1; j < 16; j++) {
				if (balls[j].pocketed) continue;
				glm::vec2 delta = balls[j].p - balls[i].p;
				float dist = glm::length(delta);
				if (dist >= 2.0f * BALL_R || dist < 1e-6f) continue;
				glm::vec2 n = delta / dist;
				// le despartim (sa nu ramana una in alta)
				float overlap = 2.0f * BALL_R - dist;
				balls[i].p -= n * (overlap * 0.5f);
				balls[j].p += n * (overlap * 0.5f);
				// viteza cu care se apropie, de-a lungul liniei centrelor
				float approach = glm::dot(balls[i].v - balls[j].v, n);
				if (approach <= 0.0f) continue;            // deja se departeaza
				float impulse = approach * (1.0f + E_BALL) * 0.5f;
				balls[i].v -= impulse * n;
				balls[j].v += impulse * n;
			}
		}
	}
	// animatia de cadere in buzunar
	for (Ball& b : balls)
		if (b.pocketed && b.sink < 1.0f) b.sink = glm::min(1.0f, b.sink + deltaTime * 2.5f);
}

void drawPool(const glm::mat4& sceneMatrix) {
	glUniform1f(specularStrengthLoc, 0.25f);
	drawObject(poolRoom, sceneMatrix, myCustomShader);

	glUniform1f(emissiveLoc, 0.9f);                  
	drawObject(poolGlow, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);

	
	glUniform1f(specularStrengthLoc, 0.9f); 
	for (const Ball& b : balls) {
		if (b.pocketed && b.sink >= 1.0f) continue;  
		glm::vec2 p = b.p;
		float drop = 0.0f;
		if (b.pocketed) {
			p = glm::mix(b.p, b.pocket, glm::min(1.0f, b.sink * 2.0f));
			drop = b.sink * b.sink * 0.12f;
		}
		glm::vec3 pos(TABLE_A_C.x + p.x, TABLE_TOP + BALL_R - drop, TABLE_A_C.y + p.y);
		glm::mat4 model = glm::translate(sceneMatrix, pos) * glm::mat4_cast(b.q);
		drawObject(ballModels[&b - balls], model, myCustomShader);
	}

	
	if (cueActive) {
		float gap;
		if (cueT < 0.6f)       gap = 0.03f + 0.22f * (cueT / 0.6f);                    // se trage inapoi
		else if (cueT < 0.75f) gap = 0.25f * (1.0f - (cueT - 0.6f) / 0.15f);         // impinge
		else                   gap = -0.04f * glm::min(1.0f, (cueT - 0.75f) / 0.2f);  // urmareste lovitura
		glm::vec2 tip2 = cueOrigin - cueAim * (BALL_R + gap);
		glm::vec3 tip(TABLE_A_C.x + tip2.x, TABLE_TOP + BALL_R + 0.004f, TABLE_A_C.y + tip2.y);
		glm::vec2 butt = -cueAim;                       
		float yaw = atan2f(-butt.y, butt.x);            
		glm::mat4 model = glm::translate(sceneMatrix, tip);
		model = glm::rotate(model, yaw, glm::vec3(0.0f, 1.0f, 0.0f));
		model = glm::rotate(model, glm::radians(7.0f), glm::vec3(0.0f, 0.0f, 1.0f));  
		glUniform1f(specularStrengthLoc, 0.4f);
		drawObject(cueModel, model, myCustomShader);
	}

	// sagetile aruncate
	glUniform1f(specularStrengthLoc, 0.7f);
	for (const Dart& d : thrownDarts) {
		float s = glm::min(1.0f, d.t / DART_FLIGHT);
		const float H = 0.18f;                                           // cat de sus urca parabola
		glm::vec3 pos = glm::mix(d.from, d.to, s) + glm::vec3(0.0f, 4.0f * H * s * (1.0f - s), 0.0f);
		glm::vec3 dir = (d.to - d.from) + glm::vec3(0.0f, 4.0f * H * (1.0f - 2.0f * s), 0.0f); 
		float yaw = atan2f(-dir.z, dir.x);
		float pitch = atan2f(dir.y, glm::length(glm::vec2(dir.x, dir.z)));
		glm::mat4 model = glm::translate(sceneMatrix, pos);
		model = glm::rotate(model, yaw, glm::vec3(0.0f, 1.0f, 0.0f));
		model = glm::rotate(model, pitch, glm::vec3(0.0f, 0.0f, 1.0f));
		model = glm::rotate(model, s * glm::radians(540.0f), glm::vec3(1.0f, 0.0f, 0.0f));   // se roteste in zbor
		drawObject(dartModel, model, myCustomShader);
	}
	glUniform1f(specularStrengthLoc, 0.3f);
}


void throwDart() {
	for (const Dart& d : thrownDarts)
		if (d.t < DART_FLIGHT) return;               
	if (thrownDarts.size() >= 3) thrownDarts.clear();
	float r = 0.30f * sqrtf((rand() % 1000) / 1000.0f) * ((rand() % 1000) / 1000.0f);
	float a = (rand() % 1000) / 1000.0f * 6.2831853f;
	glm::vec3 to = BOARD_FACE + glm::vec3(0.012f, r * sinf(a), r * cosf(a));  
	thrownDarts.push_back({ DART_HAND, to, 0.0f });
}

void updateDarts() {
	for (Dart& d : thrownDarts)
		d.t = glm::min(d.t + deltaTime, DART_FLIGHT);
}


void drawTransparent(const glm::mat4& sceneMatrix) {
	glEnable(GL_BLEND);
	glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
	glDepthMask(GL_FALSE);
	glUniform1f(alphaLoc, 0.25f);
	glUniform1f(specularStrengthLoc, 0.9f);     

	drawObject(glassware, sceneMatrix, myCustomShader);
	drawObject(fridgeGlass, placeInBar(sceneMatrix, fridgeHinge, fridgeDoorAngle), myCustomShader);
	drawObject(cokeFridgeGlass, placeInBar(sceneMatrix, cokeHinge, cokeDoorAngle), myCustomShader);
	drawObject(counterGlass, sceneMatrix, myCustomShader);
	if (!mugHeld) drawObject(tapMug, glm::translate(sceneMatrix, MUG_BASE), myCustomShader);
	drawObject(phoneBoothGlass, sceneMatrix, myCustomShader);
	drawObject(jukeGlass, sceneMatrix, myCustomShader);
	drawObject(windowsGlass, sceneMatrix, myCustomShader);  

	glUniform1f(specularStrengthLoc, 0.3f);
	glUniform1f(alphaLoc, 1.0f);
	glDepthMask(GL_TRUE);
	glDisable(GL_BLEND);
}


void drawEntrance(const glm::mat4& sceneMatrix) {
	// becul din antreu: lumina de baza, cu o mica palpaire (bec vechi)
	float t = (float)glfwGetTime();
	float flick = 0.9f + 0.1f * sinf(t * 23.0f) * sinf(t * 1.7f);
	pointLights[entranceLampIndex].color = glm::vec3(1.0f, 0.78f, 0.45f) * flick;

	drawObject(entranceModel, sceneMatrix, myCustomShader);
	drawObject(windowsModel, sceneMatrix, myCustomShader);

	// beculetele de Craciun de deasupra cortinelor: doua seturi
	glUniform1f(emissiveLoc, 0.15f + 0.85f * treeA);
	drawObject(entranceLightsA, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.15f + 0.85f * treeB);
	drawObject(entranceLightsB, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 0.0f);

	if (!shadowPass) {
		glUniform1f(emissiveLoc, 0.85f * flick);
		drawObject(entranceGlow, sceneMatrix, myCustomShader);
		glUniform1f(emissiveLoc, 0.45f);                
		drawObject(windowsGlow, sceneMatrix, myCustomShader);
		glUniform1f(emissiveLoc, 0.0f);
	}
}


void drawMainRoom(const glm::mat4& sceneMatrix) {
	glUniform1f(specularStrengthLoc, 0.6f);           
	drawObject(mainroomModel, sceneMatrix, myCustomShader);
	glUniform1f(specularStrengthLoc, 0.3f);

	float t = (float)glfwGetTime();
	float pin = fmodf(t * 4.0f, 2.0f) < 1.0f ? 1.0f : 0.0f;
	pointLights[pinballLightIndex].color = glm::vec3(0.6f, 0.4f, 0.8f) * (0.7f + 0.3f * pin);
	glUniform1f(emissiveLoc, 0.1f + 0.9f * pin);
	drawObject(pinballA, sceneMatrix, myCustomShader);
	glUniform1f(emissiveLoc, 1.0f - 0.9f * pin);
	drawObject(pinballB, sceneMatrix, myCustomShader);
	if (!shadowPass) {
		glUniform1f(emissiveLoc, 0.9f);
		drawObject(mainroomGlow, sceneMatrix, myCustomShader);
	}
	glUniform1f(emissiveLoc, 0.0f);
}

void drawOpaqueScene(const glm::mat4& sceneMatrix) {
	drawObject(barModel, sceneMatrix, myCustomShader);

	drawSanta(sceneMatrix);
	drawProps(sceneMatrix);
	drawFan(sceneMatrix);
	drawShelvesAndFridge(sceneMatrix);
	drawCokeFridge(sceneMatrix);
	drawCounter(sceneMatrix);
	drawPhoneBooth(sceneMatrix);
	drawTree(sceneMatrix);
	drawLounge(sceneMatrix);
	drawKitchen(sceneMatrix);
	drawStorage(sceneMatrix);
	drawPool(sceneMatrix);
	drawBathrooms(sceneMatrix);
	drawExterior(sceneMatrix);
	drawEntrance(sceneMatrix);
	drawMainRoom(sceneMatrix);
}


void renderShadowMap(const glm::mat4& sceneMatrix) {
	lightSpaceTrMatrix = computeLightSpaceMatrix(sceneMatrix);
	if (!shadowsOn) return;
	depthShader.useShaderProgram();
	glUniformMatrix4fv(depthLightSpaceLoc, 1, GL_FALSE, glm::value_ptr(lightSpaceTrMatrix));
	glViewport(0, 0, SHADOW_SIZE, SHADOW_SIZE);
	glBindFramebuffer(GL_FRAMEBUFFER, shadowFBO);
	glClear(GL_DEPTH_BUFFER_BIT);
	glDisable(GL_CULL_FACE);   
	shadowPass = true;
	drawOpaqueScene(sceneMatrix);
	shadowPass = false;
	glEnable(GL_CULL_FACE);
	glBindFramebuffer(GL_FRAMEBUFFER, 0);
	glViewport(0, 0, retina_width, retina_height);
	myCustomShader.useShaderProgram();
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
	updateFan();
	updateFridge();
	updateTree();
	updateLounge();
	updateKitchen();
	updateStorage();
	updateExterior();
	updateSanta();
	updatePool();
	updateDarts();
	updateCokeFridge(sceneMatrix);
	updateBeerTap();

	renderShadowMap(sceneMatrix);

	glUniformMatrix4fv(lightSpaceLoc, 1, GL_FALSE, glm::value_ptr(lightSpaceTrMatrix));
	glUniform1i(shadowsOnLoc, shadowsOn ? 1 : 0);
	glUniform1i(flatShadingLoc, flatShadingOn ? 1 : 0);
	glUniform1f(fogDensityLoc, fogOn ? FOG_DENSITY : 0.0f);
	glActiveTexture(GL_TEXTURE3);
	glBindTexture(GL_TEXTURE_2D, depthMapTexture);
	glActiveTexture(GL_TEXTURE0);

	glm::mat4 sceneToEye = view * sceneMatrix;

	// luna: e o DIRECTIE, deci folosim doar partea de rotatie (mat3), fara translatie
	glm::vec3 lightDirEye = glm::normalize(glm::mat3(sceneToEye) * lightDir);
	glUniform3fv(lightDirLoc, 1, glm::value_ptr(lightDirEye));

	// becurile: sunt POZITII, deci folosim matricea completa 
	glm::vec3 moon = (lightMode == 2) ? glm::vec3(0.0f) : lightColor;
	glUniform3fv(lightColorLoc, 1, glm::value_ptr(moon));
	int n = (lightMode == 1) ? 0 : (int)std::min(pointLights.size(), (size_t)MAX_POINT_LIGHTS);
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

	
	int ns = (lightMode == 1) ? 0 : (int)std::min(spotLights.size(), (size_t)MAX_SPOT_LIGHTS);
	std::vector<glm::vec3> sPos(ns), sDir(ns), sCol(ns);
	std::vector<glm::vec2> sCut(ns);
	for (int i = 0; i < ns; i++) {
		sPos[i] = glm::vec3(sceneToEye * glm::vec4(spotLights[i].position, 1.0f));
		sDir[i] = glm::normalize(glm::mat3(sceneToEye) * spotLights[i].direction);
		sCol[i] = spotLights[i].color;
		sCut[i] = glm::vec2(spotLights[i].cosInner, spotLights[i].cosOuter);
	}
	glUniform1i(numSpotLightsLoc, ns);
	if (ns > 0) {
		glUniform3fv(spotPosEyeLoc, ns, glm::value_ptr(sPos[0]));
		glUniform3fv(spotDirEyeLoc, ns, glm::value_ptr(sDir[0]));
		glUniform3fv(spotColorLoc, ns, glm::value_ptr(sCol[0]));
		glUniform2fv(spotCutoffLoc, ns, glm::value_ptr(sCut[0]));
	}


	drawOpaqueScene(sceneMatrix);
	drawSnow(sceneMatrix);
	drawSkybox(sceneMatrix);

	drawTransparent(sceneMatrix);
	drawParticles(sceneMatrix);
	drawHeldMug(sceneMatrix);
	drawHeldDrink(sceneMatrix);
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
	initShadowMap();
	initSkybox();
	myCamera.rotate(pitch, yaw);

	lastFrameTime = glfwGetTime();

	while (!glfwWindowShouldClose(glWindow)) {
		// cat timp a trecut de la cadrul anterior
		double now = glfwGetTime();
		deltaTime = (float)(now - lastFrameTime);
		lastFrameTime = now;

		updateTour();
		processMovement();
		renderScene();

		glfwPollEvents();
		glfwSwapBuffers(glWindow);
	}

	cleanup();
	return 0;
}
