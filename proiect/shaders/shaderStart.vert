#version 410 core

// vertex shader are 2 roluri:
// - sa spuna unde apare varful pe ecran, scriind in gl_Position
// - sa pregateasca date pentru fragment shader, care va rula pt fiecare pixel calculand culoarea (lumina + textura + umbra + ceata)

layout(location=0) in vec3 vPosition;   // pozitia varfului in spatiul obiectului
layout(location=1) in vec3 vNormal;     // normala varfului
layout(location=2) in vec2 vTexCoords;  // coordonatele de textura ale varfului

out vec4 fPosEye;      // pozitia varfului in spatiul camerei
out vec3 fNormal;      // normala varfului in spatiul camerei
out vec2 fTexCoords;   // coordonatele UV
out vec4 fPosLightSpace;   // pozitia vazuta din luna (pentru umbre)

uniform mat4 model;
uniform mat4 view;
uniform mat4 projection;
uniform mat3 normalMatrix; // matricea pt normale, calculata in main pe cpu ca inversa transpusei
uniform mat4 lightSpaceTrMatrix; // matricea pentru umbre, calculata in main pe cpu ca projection * view doar ca pentru lumina directionala

void main()
{
	fPosEye = view * model * vec4(vPosition, 1.0f);
	fNormal = normalize(normalMatrix * vNormal);
	fTexCoords = vTexCoords; // coordonatele uv trec mai departe neschimbate
	fPosLightSpace = lightSpaceTrMatrix * model * vec4(vPosition, 1.0f); // calculeaza pozitia varfului vazuta din sursa de lumina (luna), necesara pt umbre

	gl_Position = projection * view * model * vec4(vPosition, 1.0f);
}
