using System.Collections.Immutable;
using System.Reflection.Metadata;
using System.Reflection.Metadata.Ecma335;
using System.Reflection.PortableExecutable;

const string packageId = "AmongUs.GameLibs.Steam";
const string packageVersion = "2026.9.29";
const string interopVersion = "1.4.6-ci.426";
var cacheRoot = Path.Combine(
    Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
    ".bepinex",
    "game-libs",
    packageId,
    packageVersion,
    "interop",
    interopVersion);

if (!Directory.Exists(cacheRoot))
{
    global::System.Console.Error.WriteLine($"Interop cache directory was not found: {cacheRoot}");
    return 2;
}

var targets = new HashSet<string>(StringComparer.Ordinal) { "SkinViewData", "SkinData", "SupportedLangs", "StringNames" };
var deepTargets = new HashSet<string>(StringComparer.Ordinal)
{
    "LanguageUnit", "TranslationController", "TranslatedImageSet", "ITranslatedText", "TextTranslatorTMP"
};
var found = new HashSet<string>(StringComparer.Ordinal);
var provider = new TypeNameProvider();

foreach (var assemblyPath in Directory.EnumerateFiles(cacheRoot, "*.dll", SearchOption.TopDirectoryOnly))
{
    using var stream = File.OpenRead(assemblyPath);
    using var pe = new PEReader(stream);
    if (!pe.HasMetadata)
        continue;

    var reader = pe.GetMetadataReader();
    foreach (var handle in reader.TypeDefinitions)
    {
        var type = reader.GetTypeDefinition(handle);
        var name = reader.GetString(type.Name);
        var isLocalizationCandidate =
            name.Contains("Language", StringComparison.OrdinalIgnoreCase) ||
            name.Contains("Translation", StringComparison.OrdinalIgnoreCase) ||
            name.Contains("TextTranslator", StringComparison.OrdinalIgnoreCase);
        if (!targets.Contains(name) && !isLocalizationCandidate && !deepTargets.Contains(name))
            continue;

        if (targets.Contains(name))
            found.Add(name);
        var ns = reader.GetString(type.Namespace);
        var fullTypeName = string.IsNullOrEmpty(ns) ? name : ns + "." + name;
        global::System.Console.WriteLine($"{(isLocalizationCandidate ? "CANDIDATE_TYPE" : "TYPE")} {Path.GetFileName(assemblyPath)}::{fullTypeName}");

        if (isLocalizationCandidate || deepTargets.Contains(name))
        {
            if (deepTargets.Contains(name))
            {
                foreach (var fieldHandle in type.GetFields())
                {
                    var field = reader.GetFieldDefinition(fieldHandle);
                    var signatureReader = reader.GetBlobReader(field.Signature);
                    var decoder = new SignatureDecoder<string, object?>(provider, reader, genericContext: null);
                    var fieldType = decoder.DecodeFieldSignature(ref signatureReader);
                    global::System.Console.WriteLine($"DETAIL_FIELD {fullTypeName}::{reader.GetString(field.Name)} : {fieldType}");
                }
            }
            foreach (var propertyHandle in type.GetProperties())
            {
                var property = reader.GetPropertyDefinition(propertyHandle);
                var signature = property.DecodeSignature(provider, genericContext: null);
                var parameters = string.Join(", ", signature.ParameterTypes);
                global::System.Console.WriteLine($"CANDIDATE_PROPERTY {fullTypeName}::{reader.GetString(property.Name)} : {signature.ReturnType}({parameters})");
            }
            foreach (var methodHandle in type.GetMethods())
            {
                var method = reader.GetMethodDefinition(methodHandle);
                var signature = method.DecodeSignature(provider, genericContext: null);
                var parameters = string.Join(", ", signature.ParameterTypes);
                global::System.Console.WriteLine($"CANDIDATE_METHOD {fullTypeName}::{reader.GetString(method.Name)} : {signature.ReturnType}({parameters})");
            }
            continue;
        }

        foreach (var fieldHandle in type.GetFields())
        {
            var field = reader.GetFieldDefinition(fieldHandle);
            var signatureReader = reader.GetBlobReader(field.Signature);
            var decoder = new SignatureDecoder<string, object?>(provider, reader, genericContext: null);
            var fieldType = decoder.DecodeFieldSignature(ref signatureReader);
            var fieldName = reader.GetString(field.Name);
            if (name == "StringNames")
            {
                var relevant = new[] { "Start", "Play", "Setting", "Lobby", "Game", "Custom", "Menu", "Crew", "Impostor", "Map", "Quit", "Account", "Online", "Local", "Find", "Host", "Public", "Private" };
                if (!relevant.Any(term => fieldName.Contains(term, StringComparison.OrdinalIgnoreCase)))
                    continue;
                global::System.Console.WriteLine($"STRING_NAME {fieldName}");
            }
            else
            {
                global::System.Console.WriteLine($"FIELD {fieldType} {fieldName}");
            }
            var defaultValueHandle = field.GetDefaultValue();
            if (!defaultValueHandle.IsNil)
            {
                var constant = reader.GetConstant(defaultValueHandle);
                var rawValue = Convert.ToHexString(reader.GetBlobBytes(constant.Value));
                global::System.Console.WriteLine($"CONSTANT {fieldName} {constant.TypeCode} 0x{rawValue}");
            }
        }

        foreach (var propertyHandle in type.GetProperties())
        {
            var property = reader.GetPropertyDefinition(propertyHandle);
            var signature = property.DecodeSignature(provider, genericContext: null);
            var parameters = string.Join(", ", signature.ParameterTypes);
            global::System.Console.WriteLine($"PROPERTY {signature.ReturnType} {reader.GetString(property.Name)}({parameters})");
        }

        foreach (var methodHandle in type.GetMethods())
        {
            var method = reader.GetMethodDefinition(methodHandle);
            var signature = method.DecodeSignature(provider, genericContext: null);
            var parameters = string.Join(", ", signature.ParameterTypes);
            global::System.Console.WriteLine($"METHOD {signature.ReturnType} {reader.GetString(method.Name)}({parameters})");
        }
    }
}

foreach (var missing in targets.Except(found))
    global::System.Console.WriteLine($"NOT_FOUND {missing}");

global::System.Console.WriteLine($"INSPECTED_ASSEMBLIES {Directory.EnumerateFiles(cacheRoot, "*.dll").Count()}");
global::System.Console.WriteLine("METADATA_ONLY_OUTPUT; no game binaries or generated assemblies are exported.");
return 0;

sealed class TypeNameProvider : ISignatureTypeProvider<string, object?>
{
    public string GetArrayType(string elementType, ArrayShape shape) => elementType + "[" + new string(',', Math.Max(0, shape.Rank - 1)) + "]";
    public string GetByReferenceType(string elementType) => elementType + "&";
    public string GetFunctionPointerType(MethodSignature<string> signature) => "methodptr";
    public string GetGenericInstantiation(string genericType, ImmutableArray<string> typeArguments) => genericType + "<" + string.Join(", ", typeArguments) + ">";
    public string GetGenericMethodParameter(object? genericContext, int index) => "!!" + index;
    public string GetGenericTypeParameter(object? genericContext, int index) => "!" + index;
    public string GetModifiedType(string modifier, string unmodifiedType, bool isRequired) => unmodifiedType;
    public string GetPinnedType(string elementType) => elementType + " pinned";
    public string GetPointerType(string elementType) => elementType + "*";
    public string GetPrimitiveType(PrimitiveTypeCode typeCode) => typeCode.ToString();
    public string GetSZArrayType(string elementType) => elementType + "[]";

    public string GetTypeFromDefinition(MetadataReader reader, TypeDefinitionHandle handle, byte rawTypeKind)
    {
        var type = reader.GetTypeDefinition(handle);
        var name = reader.GetString(type.Name);
        var ns = reader.GetString(type.Namespace);
        return string.IsNullOrEmpty(ns) ? name : ns + "." + name;
    }

    public string GetTypeFromReference(MetadataReader reader, TypeReferenceHandle handle, byte rawTypeKind)
    {
        var type = reader.GetTypeReference(handle);
        var name = reader.GetString(type.Name);
        var ns = reader.GetString(type.Namespace);
        return string.IsNullOrEmpty(ns) ? name : ns + "." + name;
    }

    public string GetTypeFromSpecification(MetadataReader reader, object? genericContext, TypeSpecificationHandle handle, byte rawTypeKind)
        => reader.GetTypeSpecification(handle).DecodeSignature(this, genericContext);
}
