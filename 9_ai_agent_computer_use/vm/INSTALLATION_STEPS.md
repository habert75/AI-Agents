# Install VMWare

https://www.vmware.com/products/desktop-hypervisor/workstation-and-fusion

# Install Windows 11

1a. Visit [Microsoft Evaluation Center](https://info.microsoft.com/ww-landing-windows-11-enterprise.html), accept the Terms of Service, and download a **Windows 11 Enterprise Evaluation (90-day trial, English, United States)** ISO file [~6GB] 64-bit edition !!

1b. Visit [Windows Software Download center](https://www.microsoft.com/en-us/software-download/windows11), download **Windows 11 (multi-edition ISO for x64 devices)** - Win11_24H2_English_x64.iso [~6GB]

## Windows Installation steps:

Encryption password: 12345678

Set Memory (RAM) to 8GB or 16GB

Computer name: CUVM

When reaching the "Sign in" screen with Microsoft account
Shift + F10 => opens command prompt
Write `start ms-cxh:localonly` and hit Enter

Create a local user:
Lukas
1234

## Windows After-Installation steps:

Edit a Power plan.

- Turn off display - never
- Put the computer to sleep - never

Install VMWare Tools = Enable copy-paste from host machine

Install NodeJS
Install Python
Install uv
Install VSCode

## Share a MCP server project

1. Right click on Computer in "My Computer" sidebar in WMware
2. Choose settings
3. Select Options tab
4. Select Shared Folders
5. Add new with path to the project

6. In the Virtual PC choose Network
7. Choose vmware-host computer
8. Choose Shared Folders
9. Choose the Folder where is share the whole project
10. Copy it into a C:/Projects

11. Open it in VSCode

## Port forwarding

1. In the top menu bar in VMWare select Edit > Virtual Network Editor
2. Click on VMnet 8 - NAT
3. Click on "Change Settings" > Select Yes
4. Click on VMnet 8 - NAT
5. Click on NAT Settings...
6. Click on Add...
7. Set:
   Host Port: 8000
   Virtual machine IP address: <Virtual machine IP adress>
   Virtual machine port: 8000
   Description: MCP Computer Control
