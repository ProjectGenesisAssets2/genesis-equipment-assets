using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

public static class AbyssMap
{
    const string Folder = "Assets/AbyssV001";
    [MenuItem("Public Lab/Abyss V001/Create review scene")]
    public static void Create()
    {
        string path = Folder + "/Abyss.fbx";
        if (!File.Exists(path)) throw new FileNotFoundException(path);
        if (File.Exists(Folder + "/Review.unity")) throw new IOException("Review scene exists. Use a clean copy.");
        if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        AssetDatabase.Refresh();
        var model = AssetDatabase.LoadAssetAtPath<GameObject>(path);
        if (!model) throw new InvalidOperationException("Cannot import FBX");
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var root = (GameObject)PrefabUtility.InstantiatePrefab(model);
        var groups = root.GetComponentsInChildren<Transform>().Select(t => t.name).ToHashSet();
        foreach (var team in new[]{"A","B"})
        {
            if (!groups.Contains("Nexus_"+team)) throw new Exception("Missing nexus");
            foreach (var lane in new[]{"left","center","right"})
            foreach (var tier in new[]{"outer","middle","inner"})
                if (!groups.Contains($"Tower_{team}_{lane}_{tier}")) throw new Exception("Missing tower");
        }
        if (!(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset))
        {
            var data = ScriptableObject.CreateInstance<UniversalRendererData>();
            AssetDatabase.CreateAsset(data, Folder+"/Renderer.asset");
            var pipeline = ScriptableObject.CreateInstance<UniversalRenderPipelineAsset>();
            var so = new SerializedObject(pipeline);
            var list = so.FindProperty("m_RendererDataList");
            if (list == null) throw new Exception("Review renderer setup for this URP release");
            list.arraySize = 1;
            list.GetArrayElementAtIndex(0).objectReferenceValue = data;
            so.ApplyModifiedPropertiesWithoutUndo();
            AssetDatabase.CreateAsset(pipeline,Folder+"/Pipeline.asset");
            GraphicsSettings.defaultRenderPipeline = pipeline;
            QualitySettings.renderPipeline = pipeline;
        }
        var shader = Shader.Find("Universal Render Pipeline/Lit");
        if (!shader) throw new InvalidOperationException("Missing URP Lit");
        var materials = new Dictionary<string,Material>();
        var bounds = new Bounds(Vector3.zero,Vector3.zero);
        foreach (var renderer in root.GetComponentsInChildren<MeshRenderer>())
        {
            bounds.Encapsulate(renderer.bounds);
            var key = renderer.name.Substring(renderer.name.LastIndexOf('_')+1).Split('.')[0];
            if (!materials.TryGetValue(key, out var mat))
            {
                mat = new Material(shader);
                var source = renderer.sharedMaterial;
                var color = source && source.HasProperty("_Color") ? source.GetColor("_Color") : Color.gray;
                if (source && source.HasProperty("_BaseColor")) color = source.GetColor("_BaseColor");
                mat.SetColor("_BaseColor", color);
                mat.SetFloat("_Smoothness", key=="brass" ? .66f : .18f);
                mat.SetFloat("_Metallic",key=="brass" ? .72f : 0f);
                if (new[]{"A","B","ember","rift","purple"}.Contains(key))
                {
                    mat.EnableKeyword("_EMISSION");
                    mat.SetColor("_EmissionColor",color*2f);
                }
                AssetDatabase.CreateAsset(mat, Folder+"/Surface_"+key+".mat");
                materials.Add(key,mat);
            }
            renderer.sharedMaterial = mat;
            PrefabUtility.RecordPrefabInstancePropertyModifications(renderer);
        }
        if (bounds.size.z < 140 || bounds.size.z > 180) throw new Exception("Check FBX axes and scale: "+bounds.size);
        var cam = new GameObject("Survey").AddComponent<Camera>();
        cam.tag = "MainCamera";
        cam.orthographic = true;
        cam.orthographicSize = 80;
        cam.transform.position = new Vector3(0,175,-88);
        cam.transform.LookAt(Vector3.zero);
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(.025f,.036f,.06f);
        var light = new GameObject("Evening").AddComponent<Light>();
        light.type = LightType.Directional;
        light.transform.rotation = Quaternion.Euler(42,-33,0);
        light.color = new Color(1,.85f,.67f);
        light.intensity = 1.6f;
        light.shadows = LightShadows.Soft;
        RenderSettings.ambientMode = AmbientMode.Flat;
        RenderSettings.ambientLight = new Color(.43f,.48f,.6f);
        if (!EditorSceneManager.SaveScene(scene,Folder+"/Review.unity")) throw new IOException("Cannot save");
        AssetDatabase.SaveAssets();
    }
}
