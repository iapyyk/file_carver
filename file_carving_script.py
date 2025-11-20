import os
import argparse
from PIL import Image

def find_jpg_start(image):
    jpeg_start = b'\xff\xd8\xff'
    points = []
    point = 0
    while point < len(image):
        found_point = image.find(jpeg_start, point)
        if found_point == -1:
            break
        points.append(found_point)
        point = found_point + 1
    return points

def find_jpg_end(image, start_point):
    jpeg_end = b'\xff\xd9'
    end_pos = image.find(jpeg_end, start_point)
    if end_pos != -1:
        # include the marker
        return end_pos + 2  
    return None

def find_complete_jpgs(image, image_name, start_points):
    complete_jpgs = []
    for point in start_points:
        end_point = find_jpg_end(image, point)
        if end_point:
            jpg = image[point:end_point]
            complete_jpgs.append((image_name, point, jpg))
    return complete_jpgs

def find_incomplete_jpgs(image, image_name, jpg_start_points):
    incomplete_jpgs = []
    for point in jpg_start_points:
        end_point = find_jpg_end(image, point)
        if not end_point:
            incomplete_jpgs.append((image_name, point, len(image) - point))
    return incomplete_jpgs

def combine_jpg_parts(image1, image2, jpg_start_points1, jpg_start_points2, reconstructed_images):
    for point1 in jpg_start_points1:
        part1 = image1[point1:]
        for point2 in jpg_start_points2:
            end_point2 = find_jpg_end(image2, point2)
            if end_point2:
                combined_data = part1 + image2[:end_point2]
                reconstructed_images.append(combined_data)
    return reconstructed_images

def read_file(file_path):
    with open(file_path, 'rb') as f:
        return f.read()

def extract_hidden_parts(file1_path, file2_path, output_path):

    data1 = read_file(file1_path)
    data2 = read_file(file2_path)
    
    jpg_start_points1 = find_jpg_start(data1)
    jpg_start_points2 = find_jpg_start(data2)
    
    print(f"Found {len(jpg_start_points1)} jpg start markers in image 1")
    print(f"Found {len(jpg_start_points2)} jpg start markers in image 2")
    
    # Extract complete jpgs 
    complete_jpgs1 = find_complete_jpgs(data1, 'image1', jpg_start_points1)
    complete_jpgs2 = find_complete_jpgs(data2, 'image2', jpg_start_points2)
    complete_jpgs = complete_jpgs1 + complete_jpgs2

    print(f"Found {len(complete_jpgs)} complete jpgs")
    
    # Look for incomplete jpgs (split between files)
    incomplete_jpgs = find_incomplete_jpgs(data1, 'image1', jpg_start_points1)
    incomplete_jpgs = find_incomplete_jpgs(data2, 'image2', jpg_start_points2)
    incomplete_jpgs = []
    
    print(f"Found {len(incomplete_jpgs)} potentially incomplete jpgs")
    
    # Try to combine data from both files
    reconstructed_images1 = combine_jpg_parts(data1, data2, jpg_start_points1, jpg_start_points2, [])
    reconstructed_images2 = combine_jpg_parts(data2, data1, jpg_start_points2, jpg_start_points1, [])
    reconstructed_images = reconstructed_images1 + reconstructed_images2    
    
    # Save all potential reconstructed images
    success_count = 0
    for i, img_data in enumerate(reconstructed_images):
        try:
            output_filename = f"reconstructed_{i+1}.jpg"
            with open(output_filename, 'wb') as f:
                f.write(img_data)
            
            # Verify 
            try:
                with Image.open(output_filename) as img:
                    img.verify()
                print(f"Successfully reconstructed image: {output_filename}")
                success_count += 1
            except:
                os.remove(output_filename)
                print(f"Rejected invalid image {i+1}")
                
        except Exception as e:
            print(f"Error saving image {i+1}: {e}")
    
    # Also save the complete jpgs found
    for i, (source, point, jpg_data) in enumerate(complete_jpgs):
        try:
            output_filename = f"complete_{source}_{i+1}.jpg"
            with open(output_filename, 'wb') as f:
                f.write(jpg_data)
            
            # Verify
            try:
                with Image.open(output_filename) as img:
                    img.verify()
                print(f"Found complete image: {output_filename}")
                success_count += 1
            except:
                os.remove(output_filename)
                print(f"Rejected invalid complete image from {source}")
                
        except Exception as e:
            print(f"Error saving complete image {i+1}: {e}")
    
    if success_count == 0:
        print("No valid images found")
    
    return success_count

def main():
    parser = argparse.ArgumentParser(description='Extract hidden jpg from two files')
    parser.add_argument('file1', help='First jpg file')
    parser.add_argument('file2', help='Second jpg file')
    parser.add_argument('-o', '--output', default='extracted', help='Output file prefix')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.file1):
        print(f"Error: File {args.file1} not found")
        return
    
    if not os.path.exists(args.file2):
        print(f"Error: File {args.file2} not found")
        return
    
    print("Starting jpg extraction")
    success_count = extract_hidden_parts(args.file1, args.file2, args.output)
    
    if success_count > 0:
        print(f"\nSuccessfully reconstructed {success_count} image(s)")
    else:
        print("\nFailed to reconstruct the hidden image")

if __name__ == "__main__":
    main()