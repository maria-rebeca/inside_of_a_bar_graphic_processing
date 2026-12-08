#version 410 core

in vec3 fNormal; // normala suprafetei, in spatiul camerei
in vec4 fPosEye; // pozitia pixelului, in spatiul camerei
in vec2 fTexCoords;

out vec4 fColor;

// lumina directionala: luna
uniform vec3 lightDir; // directia SPRE luna, in spatiul camerei
uniform vec3 lightColor; // culoarea (si intensitatea) lunii

// lumini punctiforme
#define MAX_POINT_LIGHTS 16
uniform int  numPointLights;                       // cate becuri folosim efectiv
uniform vec3 pointLightPosEye[MAX_POINT_LIGHTS];   // pozitia, in spatiul camerei
uniform vec3 pointLightColor[MAX_POINT_LIGHTS];    // culoarea (si intensitatea)
uniform vec3 pointLightAtten[MAX_POINT_LIGHTS];    // (Kc, Kl, Kq) pentru atenuare

// lumina ambientala: un minim de lumina peste tot, ca sa nu fie nimic complet negru
uniform vec3 ambientColor;

uniform sampler2D diffuseTexture;

// 1 = obiectul lumineaza singur (ecran, LED, neon): culoarea lui apare intreaga,
//     chiar si in intuneric; 0 = obiect obisnuit, luminat doar de becuri
uniform float emissive;

const float shininess = 32.0;
uniform float specularStrength;   // cat de lucios e obiectul desenat acum (setat din main.cpp)

// Contributia unei singure lumini, cu modelul Blinn-Phong (laboratorul 8)
//   N = normala, L = directia spre lumina, V = directia spre camera
vec3 blinnPhong(vec3 N, vec3 L, vec3 V, vec3 lightCol, vec3 albedo)
{
    // difuza: cu cat suprafata e mai cu fata spre lumina, cu atat e mai luminata
    float diff = max(dot(N, L), 0.0);

    // speculara: vectorul la jumatate intre lumina si camera (half vector)
    vec3 H = normalize(L + V);
    float spec = (diff > 0.0) ? pow(max(dot(N, H), 0.0), shininess) : 0.0;

    return diff * lightCol * albedo // culoarea obiectului, luminata
         + specularStrength * spec * lightCol; // reflexul lucios are culoarea luminii
}

void main()
{
    vec3 albedo = texture(diffuseTexture, fTexCoords).rgb;  // culoarea din textura
    vec3 N = normalize(fNormal);
    vec3 V = normalize(-fPosEye.xyz);  // camera e in origine in spatiul camerei

    // pornim de la lumina ambientala
    vec3 result = ambientColor * albedo;

    // adunam luna
    result += blinnPhong(N, normalize(lightDir), V, lightColor, albedo);

    // adunam fiecare bec, slabit cu distanta
    for (int i = 0; i < numPointLights; i++) {
        vec3 toLight = pointLightPosEye[i] - fPosEye.xyz;
        float d = length(toLight);
        vec3 L = toLight / d;

        // atenuarea: 1 / (Kc + Kl*d + Kq*d^2)
        vec3 k = pointLightAtten[i];
        float attenuation = 1.0 / (k.x + k.y * d + k.z * d * d);

        result += attenuation * blinnPhong(N, L, V, pointLightColor[i], albedo);
    }

    // lumina proprie (emisie): se aduna peste tot restul
    result += emissive * albedo;

    fColor = vec4(min(result, 1.0), 1.0);
}
