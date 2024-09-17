import os

info = dict()

def read_file_content(file_path):
    data = {}

    with open(file_path, 'r') as file:
        # Read the first line (3 integers)
        line = file.readline().strip()
        first_numbers = list(map(int, line.split()))
        data['coeffs'] = first_numbers

        # Read the next two lines (S and F values)
        for _ in range(2):
            line = file.readline().strip()
            key, value = line.split()
            if key in ['S', 'F']:  
                data[key] = int(value)

        # Read the next three lines (which are 3 integers)
        colors = []
        for _ in range(data['F']):
            line = file.readline().strip()
            colors.append(int(line))
        data['colors'] = colors

        # Read U line (U and its value)
        line = file.readline().strip()
        key, value = line.split()
        if key == 'U':  
            data[key] = int(value)

        # Read the T line (T and its float value)
        line = file.readline().strip()
        key, value = line.split()
        if key == 'T':  
            data[key] = float(value)

    return data

all_data = {}
directory_path = "logs"
for filename in os.listdir(directory_path):
    file_path = os.path.join(directory_path, filename)
    if os.path.isfile(file_path):
        try:
            # Read the file and append the parsed data
            file_data = read_file_content(file_path)
            key = ".".join(map(str, file_data['coeffs']))
        
            if key in all_data:
                all_data[key].append(file_data)
            else:
                all_data[key] = [file_data]
        except Exception as e:
            print(f"Error reading {filename}: {e}")

t = 0.0
max = 0
for i in range(len(all_data['13.13.18'])):
    t += all_data['13.13.18'][i]['T']
    if all_data['13.13.18'][i]['U'] > max:
        max = all_data['13.13.18'][i]['U']
print(f"R(13, 13, 18): {max}")
print(f"Elapsed time: {t} secs")

  


