export const formats = {
    image: {
        input: ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tiff', '.tif', '.ico', '.icns', '.heic', '.heif', '.avif', '.ppm', '.sgi', '.spi', '.tga', '.psd'],
        output: ['jpg', 'png', 'webp', 'bmp', 'gif', 'tiff', 'ico', 'heic']
    },
    av: {
        input: ['.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv', '.webm', '.mpeg', '.mpg', '.m4v', '.3gp', '.3g2', '.ogg', '.ogv', '.mp3', '.wav', '.aac', '.flac', '.m4a', '.wma', '.opus', '.aiff', '.alac'],
        output: ['mp4', 'mkv', 'avi', 'mov', 'webm', 'mp3', 'wav', 'aac', 'flac', 'm4a', 'ogg']
    },
    archive: {
        input: ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.iso'],
        output: ['zip', '7z', 'tar', 'tar.gz']
    },
    doc: {
        input: ['.doc', '.docx', '.pdf', '.odt', '.rtf', '.txt', '.html', '.xls', '.xlsx', '.ppt', '.pptx'],
        output: ['pdf', 'docx', 'txt', 'html']
    },
    font: {
        input: ['.ttf', '.otf', '.woff', '.woff2', '.eot'],
        output: ['ttf', 'otf', 'woff', 'woff2']
    }
};

export const getSupportedOutputs = (filename) => {
    const ext = '.' + filename.split('.').pop().toLowerCase();
    for (const category in formats) {
        if (formats[category].input.includes(ext)) {
            return formats[category].output;
        }
    }
    return [];
};
