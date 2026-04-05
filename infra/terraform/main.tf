# 1. إنشاء Resource Group باسم المشروع الجديد
resource "azurerm_resource_group" "rg" {
  name     = "smart-inventory-rg"
  location = "East US"
  tags = {
    Project = "Smart-Inventory"
    Owner   = "Abdelrahman"
  }
}

# 2. إنشاء الشبكة الافتراضية
resource "azurerm_virtual_network" "vnet" {
  name                = "smart-inventory-vnet"
  address_space       = ["10.0.0.0/16"]
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
}

# 3. إنشاء Subnet
resource "azurerm_subnet" "subnet" {
  name                 = "smart-inventory-subnet"
  resource_group_name  = azurerm_resource_group.rg.name
  virtual_network_name = azurerm_virtual_network.vnet.name
  address_prefixes     = ["10.0.2.0/24"]
}

# 4. إنشاء عنوان IP عام (عشان نفتح الداش بورد من المتصفح)
resource "azurerm_public_ip" "pip" {
  name                = "smart-inventory-ip"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  allocation_method   = "Dynamic"
}

# 5. فتح البورتات (Network Security Group)
resource "azurerm_network_security_group" "nsg" {
  name                = "smart-inventory-nsg"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name

  security_rule {
    name                       = "Allow9000" # بورت الباك إند
    priority                   = 100
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = "9000"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }

  security_rule {
    name                       = "Allow5500" # بورت الفرونت إند
    priority                   = 110
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = "5500"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }

  security_rule {
    name                       = "Allow80"
    priority                   = 115
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = "80"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }

  security_rule {
    name                       = "SSH"
    priority                   = 120
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = "22"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }
}

# 6. كارت الشبكة (Network Interface) لربط الـ IP بالسيرفر
resource "azurerm_network_interface" "nic" {
  name                = "smart-inventory-nic"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name

  ip_configuration {
    name                          = "internal"
    subnet_id                     = azurerm_subnet.subnet.id
    private_ip_address_allocation = "Dynamic"
    public_ip_address_id          = azurerm_public_ip.pip.id
  }
}

# ربط الـ NSG بكارت الشبكة
resource "azurerm_network_interface_security_group_association" "example" {
  network_interface_id      = azurerm_network_interface.nic.id
  network_security_group_id = azurerm_network_security_group.nsg.id
}

# 7. إنشاء السيرفر (Virtual Machine)
resource "azurerm_linux_virtual_machine" "vm" {
  name                = "smart-inventory-server"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  size                = "Standard_B1s" # مناسبة للـ Student Account
  admin_username      = "abdoadmin"
  network_interface_ids = [azurerm_network_interface.nic.id]

  admin_ssh_key {
    username   = "abdoadmin"
    public_key = file("~/.ssh/id_rsa.pub") 
  }

  os_disk {
    caching              = "ReadWrite"
    storage_account_type = "Standard_LRS"
  }

  source_image_reference {
    publisher = "Canonical"
    offer     = "0001-com-ubuntu-server-jammy"
    sku       = "22_04-lts"
    version   = "latest"
  }
}

# مخرج لإظهار الـ IP بعد الانتهاء
output "server_public_ip" {
  value = azurerm_public_ip.pip.ip_address
}