#version 410 core

layout(location=0) in vec3 vPosition;
layout(location=1) in vec3 vNormal;
layout(location=2) in vec2 vTexCoords;

out vec3 fNormal;      // normala, in spatiul camerei
out vec4 fPosEye;      // pozitia, in spatiul camerei
out vec2 fTexCoords;   // coordonatele UV
out vec4 fPosLightSpace;   // pozitia vazuta "din luna" (pentru umbre)

uniform mat4 model;
uniform mat4 view;
uniform mat4 projection;
uniform mat3 normalMatrix;
uniform mat4 lightSpaceTrMatrix;
uniform vec4 clipPlaneEye;       

void main()
{
	fPosEye = view * model * vec4(vPosition, 1.0f);
	fNormal = normalize(normalMatrix * vNormal);
	fTexCoords = vTexCoords;
	fPosLightSpace = lightSpaceTrMatrix * model * vec4(vPosition, 1.0f);
	
	gl_Position = projection * view * model * vec4(vPosition, 1.0f);
	gl_ClipDistance[0] = dot(clipPlaneEye, fPosEye);
}
