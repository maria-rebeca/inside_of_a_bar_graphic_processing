#version 410 core

// atributele fiecarui varf, puse in VBO de Model3D/Mesh (Lab 3, Lab 6)
layout(location=0) in vec3 vPosition;
layout(location=1) in vec3 vNormal;
layout(location=2) in vec2 vTexCoords;

// ce trimitem mai departe spre fragment shader (perechi out/in - Lab 3)
out vec3 fNormal;      // normala, in spatiul camerei (Lab 7)
out vec4 fPosEye;      // pozitia, in spatiul camerei (Lab 7)
out vec2 fTexCoords;   // coordonatele UV (Lab 6)

uniform mat4 model;
uniform mat4 view;
uniform mat4 projection;
uniform mat3 normalMatrix;

void main()
{
	fPosEye = view * model * vec4(vPosition, 1.0f);
	fNormal = normalize(normalMatrix * vNormal);
	fTexCoords = vTexCoords;

	// local -> lume -> camera -> ecran, citit de la dreapta la stanga (Lab 5)
	gl_Position = projection * view * model * vec4(vPosition, 1.0f);
}
