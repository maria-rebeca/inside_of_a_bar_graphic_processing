#version 410 core

in vec3 fNormal;
in vec4 fPosEye; // pozitia pixelului, in spatiul camerei
in vec2 fTexCoords;
in vec4 fPosLightSpace;

out vec4 fColor;

// lumina directionala: luna
uniform vec3 lightDir;
uniform vec3 lightColor; // culoarea (si intensitatea) lunii

// lumini punctiforme
#define MAX_POINT_LIGHTS 48
uniform int  numPointLights;                      
uniform vec3 pointLightPosEye[MAX_POINT_LIGHTS];   // pozitia, in spatiul camerei
uniform vec3 pointLightColor[MAX_POINT_LIGHTS];    // culoarea (si intensitatea)
uniform vec3 pointLightAtten[MAX_POINT_LIGHTS];    // (Kc, Kl, Kq) pentru atenuare

// lumini SPOT: lampile de deasupra meselor de biliard, lampa de la darts
//   lumineaza doar in interiorul unui con: complet in unghiul interior, deloc in afara
//   unghiului exterior, iar intre ele intensitatea scade lin
#define MAX_SPOT_LIGHTS 10
uniform int  numSpotLights;
uniform vec3 spotPosEye[MAX_SPOT_LIGHTS];     // pozitia, in spatiul camerei
uniform vec3 spotDirEye[MAX_SPOT_LIGHTS];     // directia in care lumineaza, in spatiul camerei
uniform vec3 spotColor[MAX_SPOT_LIGHTS];
uniform vec2 spotCutoff[MAX_SPOT_LIGHTS];     // (cos unghi interior, cos unghi exterior)


uniform vec3 ambientColor;

uniform sampler2D diffuseTexture;

// UMBRE (shadow mapping, laboratorul 9): harta de adancime randata din directia lunii
uniform sampler2D shadowMap;
uniform int shadowsOn;

// 1 = umbrire "flat": o singura normala pe tot triunghiul; 0 = "smooth" (normalele din model)
uniform int flatShading;

// CEATA exponentiala patratica: cu cat pixelul e mai departe, cu atat e mai "inghitit" de ceata
uniform float fogDensity;   // 0 = fara ceata
uniform vec3 fogColor;

// 1 = obiectul lumineaza singur (ecran, LED, neon): culoarea lui apare intreaga,
//     chiar si in intuneric; 0 = obiect obisnuit, luminat doar de becuri
uniform float emissive;

const float shininess = 32.0;
uniform float specularStrength;   // cat de lucios e obiectul desenat acum (setat din main.cpp)

// opacitatea: 1 = obiect opac; < 1 = sticla (se amesteca cu ce e in spate, vezi blending in main.cpp)
uniform float alpha;

// Contributia unei singure lumini, cu modelul Blinn-Phong (laboratorul 8)
//   N = normala, L = directia spre lumina, V = directia spre camera

vec3 blinnPhong(vec3 N, vec3 L, vec3 V, vec3 lightCol, vec3 baseColor)
{
    // difuza: cu cat suprafata e mai cu fata spre lumina, cu atat e mai luminata
    float diff = max(dot(N, L), 0.0);

    // speculara: vectorul la jumatate intre lumina si camera (half vector)
    vec3 H = normalize(L + V);
    float spec = (diff > 0.0) ? pow(max(dot(N, H), 0.0), shininess) : 0.0;

    return diff * lightCol * baseColor // culoarea obiectului, luminata
         + specularStrength * spec * lightCol; // reflexul lucios are culoarea luminii
}

// 1 = pixelul e in umbra lunii, 0 = e luminat. PCF: facem media a 3x3 teste vecine,
// ca marginea umbrei sa fie moale, nu in trepte.
float computeShadow(vec3 N, vec3 L)
{
    if (shadowsOn == 0) return 0.0;
    vec3 p = fPosLightSpace.xyz / fPosLightSpace.w;      // impartirea perspectiva
    p = p * 0.5 + 0.5;                                   // din [-1, 1] in [0, 1]
    if (p.z > 1.0 || p.x < 0.0 || p.x > 1.0 || p.y < 0.0 || p.y > 1.0) return 0.0;
    // bias: suprafetele inclinate fata de luna au nevoie de mai mult (altfel apar dungi - "shadow acne")
    float bias = max(0.0025 * (1.0 - dot(N, L)), 0.0006);
    vec2 texel = 1.0 / vec2(textureSize(shadowMap, 0));
    float shadow = 0.0;
    for (int x = -2; x <= 2; x++)
        for (int y = -2; y <= 2; y++) {
            float closest = texture(shadowMap, p.xy + vec2(x, y) * texel).r;
            shadow += (p.z - bias > closest) ? 1.0 : 0.0;
        }
    return shadow / 25.0;                                // PCF 5x5: margini moi, fara trepte
}

void main()
{
    vec3 baseColor = texture(diffuseTexture, fTexCoords).rgb;  // culoarea din textura
    vec3 N = normalize(fNormal);
    if (flatShading == 1) {
        N = normalize(cross(dFdx(fPosEye.xyz), dFdy(fPosEye.xyz)));
    }
    vec3 V = normalize(-fPosEye.xyz);  // camera e in origine in spatiul camerei

    // pornim de la lumina ambientala
    vec3 result = ambientColor * baseColor;

    // adunam luna
    vec3 Lm = normalize(lightDir);
    float shadow = computeShadow(N, Lm);
    result += (1.0 - shadow) * blinnPhong(N, Lm, V, lightColor, baseColor);

    // adunam fiecare bec, slabit cu distanta
    for (int i = 0; i < numPointLights; i++) {
        vec3 toLight = pointLightPosEye[i] - fPosEye.xyz;
        float d = length(toLight);
        vec3 L = toLight / d;

        // atenuarea: 1 / (Kc + Kl*d + Kq*d^2)
        vec3 k = pointLightAtten[i];
        float attenuation = 1.0 / (k.x + k.y * d + k.z * d * d);

        result += attenuation * blinnPhong(N, L, V, pointLightColor[i], baseColor);
    }

    // adunam lampile spot
    for (int i = 0; i < numSpotLights; i++) {
        vec3 toLight = spotPosEye[i] - fPosEye.xyz;
        float d = length(toLight);
        vec3 L = toLight / d;
        // cat de aproape e pixelul de axa conului: cos(unghiul dintre axa si directia spre pixel)
        float cosTheta = dot(-L, normalize(spotDirEye[i]));
        float cone = smoothstep(spotCutoff[i].y, spotCutoff[i].x, cosTheta);
        float attenuation = 1.0 / (1.0 + 0.10 * d + 0.06 * d * d);
        result += cone * attenuation * blinnPhong(N, L, V, spotColor[i], baseColor);
    }

    // lumina proprie (emisie): se aduna peste tot restul
    result += emissive * baseColor;

    result = min(result, 1.0);
    if (fogDensity > 0.0) {
        float d = length(fPosEye.xyz);
        float fogFactor = clamp(exp(-pow(d * fogDensity, 2.0)), 0.0, 1.0);
        result = mix(fogColor, result, fogFactor);
    }
    fColor = vec4(result, alpha);
}
