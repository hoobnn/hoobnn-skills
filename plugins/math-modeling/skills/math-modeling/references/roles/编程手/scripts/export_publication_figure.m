function outputs = export_publication_figure(fig, outputStem, dpi, grayscalePreview, strictDesign)
%EXPORT_PUBLICATION_FIGURE 输出 SVG、PNG 与可选灰度预览。
arguments
    fig (1,1) matlab.ui.Figure
    outputStem (1,1) string
    dpi (1,1) double {mustBeInteger,mustBePositive} = 300
    grayscalePreview (1,1) logical = true
    strictDesign (1,1) logical = false
end

[folder, name, ~] = fileparts(outputStem);
if strlength(folder) == 0
    folder = ".";
end
if ~isfolder(folder)
    mkdir(folder);
end
stem = fullfile(folder, name);
svgPath = stem + ".svg";
pngPath = stem + ".png";
fig.PaperPositionMode = "auto";
drawnow;
designIssues = audit_publication_figure(fig);
if strictDesign && ~isempty(designIssues)
    error("出版设计预检未通过：%s", join(designIssues, "；"));
elseif ~isempty(designIssues)
    warning("请复核图形设计：%s", join(designIssues, "；"));
end
exportgraphics(fig, svgPath, "ContentType", "vector");
exportgraphics(fig, pngPath, "Resolution", dpi);
outputs = struct("svg", svgPath, "png", pngPath);
if grayscalePreview
    qaFolder = fullfile(folder, "_qa");
    if ~isfolder(qaFolder)
        mkdir(qaFolder);
    end
    image = imread(pngPath);
    rgb = double(image(:,:,1:3));
    if isinteger(image)
        rgb = rgb / double(intmax(class(image)));
    end
    gray = 0.2126 * rgb(:,:,1) + 0.7152 * rgb(:,:,2) + 0.0722 * rgb(:,:,3);
    grayPath = fullfile(qaFolder, name + "_grayscale.png");
    imwrite(gray, grayPath);
    outputs.grayscale = grayPath;
end
end
