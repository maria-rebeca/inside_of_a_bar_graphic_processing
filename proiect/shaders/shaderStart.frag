#version 410 core

in vec3 fNormal;
in vec4 fPosEye;
in vec2 fTexCoords;

out vec4 fColor;

// lumina directionala (Lab 7)
uniform vec3 lightDir;     // directia SPRE lumina, deja adusa in spatiul camerei
uniform vec3 lightColor;

// texturile obiectului, legate automat de Mesh::Draw dupa numele din .mtl (Lab 6, Lab 8)
uniform sampler2D diffuseTexture;    // map_Kd  - culoarea
uniform sampler2D specularTexture;   // map_Ks  - cat de lucios e fiecare punct

vec3 ambient;
float ambientStrength = 0.2f;
vec3 diffuse;
vec3 specular;
float specularStrength = 0.5f;
float shininess = 32.0f;

// Iluminare per-pixel (Phong) - Lab 7, tema 2
void computeLightComponents()
{
	vec3 cameraPosEye = vec3(0.0f);   // in spatiul camerei, camera e in origine

	vec3 normalEye = normalize(fNormal);              // interpolarea o poate "scurta", deci renormalizam
	vec3 lightDirN = normalize(lightDir);
	vec3 viewDirN  = normalize(cameraPosEye - fPosEye.xyz);

	// ambientala: putina lumina peste tot
	ambient = ambientStrength * lightColor;

	// difuza: cat de "cu fata" spre lumina e suprafata (produs scalar = cosinusul unghiului)
	diffuse = max(dot(normalEye, lightDirN), 0.0f) * lightColor;

	// speculara: luciul (Phong; o trecem pe Blinn-Phong in faza 2 - Lab 8)
	vec3 reflection = reflect(-lightDirN, normalEye);
	float specCoeff = pow(max(dot(viewDirN, reflection), 0.0f), shininess);
	specular = specularStrength * specCoeff * lightColor;
}

void main()
{
	computeLightComponents();

	// harti de iluminare (Lab 8, sectiunea 4)
	vec3 texColor = texture(diffuseTexture, fTexCoords).rgb;
	ambient  *= texColor;
	diffuse  *= texColor;
	specular *= texture(specularTexture, fTexCoords).rgb;

	vec3 color = min(ambient + diffuse + specular, 1.0f);
	fColor = vec4(color, 1.0f);
}
