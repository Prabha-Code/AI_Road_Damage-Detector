import torch
import torch.nn as nn
import torch.nn.functional as F


class RoadDamageCNN(nn.Module):
    """
    Convolutional Neural Network for road damage detection.

    Classifies road images into 4 categories:
    - Normal Road
    - Crack
    - Pothole
    - Severe Damage
    """

    def __init__(self):
        super(RoadDamageCNN, self).__init__()

        # Convolutional layers
        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)

        # Max pooling
        self.pool = nn.MaxPool2d(2, 2)

        # Dropout for regularization
        self.dropout = nn.Dropout(0.5)

        # Fully connected layers
        self.fc1 = nn.Linear(128 * 28 * 28, 256)
        self.fc2 = nn.Linear(256, 4)

        # Batch normalization
        self.batch_norm1 = nn.BatchNorm2d(32)
        self.batch_norm2 = nn.BatchNorm2d(64)
        self.batch_norm3 = nn.BatchNorm2d(128)

    def forward(self, x):
        """
        Forward pass through the network.

        Args:
            x: Input tensor of shape (batch_size, 3, 224, 224)

        Returns:
            Output logits of shape (batch_size, 4)
        """
        # Block 1
        x = self.batch_norm1(self.conv1(x))
        x = F.relu(x)
        x = self.pool(x)

        # Block 2
        x = self.batch_norm2(self.conv2(x))
        x = F.relu(x)
        x = self.pool(x)

        # Block 3
        x = self.batch_norm3(self.conv3(x))
        x = F.relu(x)
        x = self.pool(x)

        # Flatten
        x = x.view(x.size(0), -1)

        # Fully connected layers
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x)

        return x


if __name__ == "__main__":
    # Test model
    model = RoadDamageCNN()
    test_input = torch.randn(1, 3, 224, 224)
    output = model(test_input)
    print(f"Model output shape: {output.shape}")
    print(f"Expected shape: (1, 4)")
