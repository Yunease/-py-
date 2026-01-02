import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms, models
from torch.utils.data import DataLoader


# ===============================
# 1. Baseline CNN
# ===============================
class BasicCNN(nn.Module):
    def __init__(self, num_classes=10):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(32, 64, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(64, 128, 3, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1))
        )
        self.classifier = nn.Linear(128, num_classes)

    def forward(self, x):
        x = self.features(x)
        x = torch.flatten(x, 1)
        return self.classifier(x)


# ===============================
# 2. Model Factory
# ===============================
def get_model(name, num_classes=10):
    if name == "cnn":
        return BasicCNN(num_classes)
    elif name == "mobilenet":
        model = models.mobilenet_v2(pretrained=False)
        model.classifier[1] = nn.Linear(model.last_channel, num_classes)
        return model
    elif name == "shufflenet":
        model = models.shufflenet_v2_x1_0(pretrained=False)
        model.fc = nn.Linear(model.fc.in_features, num_classes)
        return model
    else:
        raise ValueError("Unknown model name")


# ===============================
# 3. Train & Test Functions
# ===============================
def train_one_epoch(model, loader, optimizer, criterion, device):
    model.train()
    total_loss = 0

    for x, y in loader:
        x, y = x.to(device), y.to(device)

        optimizer.zero_grad()
        out = model(x)
        loss = criterion(out, y)
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    return total_loss / len(loader)


@torch.no_grad()
def evaluate(model, loader, device):
    model.eval()
    correct, total = 0, 0

    for x, y in loader:
        x, y = x.to(device), y.to(device)
        out = model(x)
        pred = out.argmax(dim=1)

        correct += (pred == y).sum().item()
        total += y.size(0)

    return correct / total


# ===============================
# 4. Main
# ===============================
def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("Using device:", device)

    # -------- Dataset --------
    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.5, 0.5, 0.5),
                             (0.5, 0.5, 0.5))
    ])

    train_set = datasets.CIFAR10(
        root="./data", train=True,
        download=True, transform=transform
    )
    test_set = datasets.CIFAR10(
        root="./data", train=False,
        download=True, transform=transform
    )

    train_loader = DataLoader(
        train_set, batch_size=64, shuffle=True
    )
    test_loader = DataLoader(
        test_set, batch_size=64, shuffle=False
    )

    # -------- Choose Model --------
    model_name = "mobilenet"  
    # 可选："cnn" / "mobilenet" / "shufflenet"

    model = get_model(model_name).to(device)

    # -------- Training Setup --------
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    # -------- Train --------
    epochs = 5
    for epoch in range(epochs):
        loss = train_one_epoch(
            model, train_loader, optimizer, criterion, device
        )
        acc = evaluate(model, test_loader, device)

        print(f"Epoch [{epoch+1}/{epochs}] "
              f"Loss: {loss:.4f} "
              f"Test Acc: {acc*100:.2f}%")

    print("Training finished.")


if __name__ == "__main__":
    main()
