using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using PublicLab;

public static class LabSetup
{
    [MenuItem("Public Lab/Create synthetic URP scene")]
    public static void Create()
    {
        const string folder = "Assets/GeneratedLab";
        if (AssetDatabase.IsValidFolder(folder))
            throw new InvalidOperationException("Use a clean checkout to avoid replacing generated work.");
        string file = Path.GetFullPath(Path.Combine(Application.dataPath, "../../frames/5-1000.json"));
        var frame = JsonUtility.FromJson<LabFrame>(File.ReadAllText(file));
        frame.Validate();
        if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        AssetDatabase.CreateFolder("Assets", "GeneratedLab");
        var renderer = ScriptableObject.CreateInstance<UniversalRendererData>();
        AssetDatabase.CreateAsset(renderer, folder+"/Renderer.asset");
        var pipeline = ScriptableObject.CreateInstance<UniversalRenderPipelineAsset>();
        var settings = new SerializedObject(pipeline);
        var entries = settings.FindProperty("m_RendererDataList");
        if (entries == null) throw new InvalidOperationException("Check URP renderer serialization.");
        entries.arraySize = 1;
        entries.GetArrayElementAtIndex(0).objectReferenceValue = renderer;
        settings.ApplyModifiedPropertiesWithoutUndo();
        AssetDatabase.CreateAsset(pipeline, folder+"/Pipeline.asset");
        GraphicsSettings.defaultRenderPipeline = pipeline;
        QualitySettings.renderPipeline = pipeline;
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var cam = new GameObject("Overview").AddComponent<Camera>();
        cam.orthographic = true;
        cam.orthographicSize = 88;
        cam.transform.SetPositionAndRotation(new Vector3(0,120,0), Quaternion.Euler(90,0,0));
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(.035f,.055f,.09f);
        var shader = Shader.Find("Universal Render Pipeline/Unlit");
        if (shader == null) throw new InvalidOperationException("Missing URP Unlit");
        var teams = new Material[2];
        for(int i=0;i<2;i++)
        {
            teams[i] = new Material(shader) { enableInstancing = true };
            teams[i].SetColor("_BaseColor", i==0 ? Color.cyan : new Color(1,.45f,.18f));
            AssetDatabase.CreateAsset(teams[i], folder+"/Team"+i+".mat");
        }
        foreach (var u in frame.units)
        {
            var marker = GameObject.CreatePrimitive(PrimitiveType.Cube);
            UnityEngine.Object.DestroyImmediate(marker.GetComponent<Collider>());
            marker.name = "Marker "+u.id;
            marker.transform.position = new Vector3(u.x,0,u.z);
            marker.transform.localScale = Vector3.one * .8f;
            marker.GetComponent<MeshRenderer>().sharedMaterial = teams[u.team];
        }
        if (!EditorSceneManager.SaveScene(scene,folder+"/Overview.unity"))
            throw new IOException("Could not save lab scene");
        AssetDatabase.SaveAssets();
        Debug.Log("Synthetic URP scene generated. Markers: "+frame.units.Length);
    }
}
