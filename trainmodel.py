"""
DeepSeek: Dataset Creator & ML Model Trainer
This script creates a steganography dataset and trains the ML model
"""

import os
import cv2
import numpy as np
from pathlib import Path
import pickle
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

class DatasetCreator:
    """Creates steganography dataset from normal images"""
    
    def __init__(self, input_dir, output_dir):
        self.input_dir = input_dir
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'clean'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'stego'), exist_ok=True)
    
    def create_lsb_stego(self, image, message_ratio=0.3):
        """Embed random data in LSB"""
        stego = image.copy()
        
        # Calculate how many bits to embed
        total_pixels = image.shape[0] * image.shape[1] * image.shape[2]
        bits_to_embed = int(total_pixels * message_ratio)
        
        # Generate random message
        message_bits = np.random.randint(0, 2, bits_to_embed)
        
        # Embed in LSB
        flat_img = stego.flatten()
        for i in range(bits_to_embed):
            # Clear LSB and set new bit
            flat_img[i] = (flat_img[i] & 0xFE) | message_bits[i]
        
        stego = flat_img.reshape(image.shape)
        return stego
    
    def process_images(self, num_images=None):
        """Process images to create clean and stego versions"""
        
        # Get all images from input directory
        image_files = []
        for ext in ['*.jpg', '*.jpeg', '*.png', '*.bmp']:
            image_files.extend(Path(self.input_dir).glob(ext))
        
        if num_images:
            image_files = image_files[:num_images]
        
        print(f"Found {len(image_files)} images")
        
        clean_count = 0
        stego_count = 0
        
        for idx, img_path in enumerate(image_files):
            print(f"Processing {idx+1}/{len(image_files)}: {img_path.name}")
            
            # Read image
            img = cv2.imread(str(img_path))
            if img is None:
                print(f"  Skipped (couldn't read)")
                continue
            
            # Resize to standard size (faster processing)
            img = cv2.resize(img, (512, 512))
            
            # Save clean version
            clean_path = os.path.join(self.output_dir, 'clean', f'clean_{idx:04d}.png')
            cv2.imwrite(clean_path, img)
            clean_count += 1
            
            # Create and save stego version
            stego_img = self.create_lsb_stego(img, message_ratio=0.3)
            stego_path = os.path.join(self.output_dir, 'stego', f'stego_{idx:04d}.png')
            cv2.imwrite(stego_path, stego_img)
            stego_count += 1
        
        print(f"\n✓ Dataset created!")
        print(f"  Clean images: {clean_count}")
        print(f"  Stego images: {stego_count}")
        print(f"  Total: {clean_count + stego_count}")
        
        return clean_count, stego_count


class StegoModelTrainer:
    """Train ML model for steganography detection"""
    
    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        self.feature_names = []
    
    def extract_features(self, img):
        """Extract statistical features from image"""
        features = []
        
        for channel in range(img.shape[2]):
            channel_data = img[:, :, channel]
            
            # 1. LSB Entropy
            lsb = channel_data & 1
            hist, _ = np.histogram(lsb.flatten(), bins=2, range=(0, 2))
            prob = hist / hist.sum()
            entropy = -np.sum(prob * np.log2(prob + 1e-10))
            features.append(entropy)
            
            # 2. Chi-Square Test
            observed = np.bincount(channel_data.flatten(), minlength=256)
            expected = np.full(256, channel_data.size / 256)
            chi2, p_value = stats.chisquare(observed, expected)
            features.append(chi2)
            features.append(p_value)
            
            # 3. Pixel Correlation (horizontal)
            h_corr = np.corrcoef(channel_data[:-1].flatten(), 
                                 channel_data[1:].flatten())[0, 1]
            features.append(h_corr)
            
            # 4. Histogram Statistics
            hist_mean = np.mean(observed)
            hist_std = np.std(observed)
            features.append(hist_mean)
            features.append(hist_std)
        
        return np.array(features)
    
    def load_dataset(self, dataset_dir):
        """Load images and extract features"""
        
        print("Loading dataset and extracting features...")
        
        X = []  # Features
        y = []  # Labels (0=clean, 1=stego)
        
        # Load clean images
        clean_dir = os.path.join(dataset_dir, 'clean')
        clean_files = list(Path(clean_dir).glob('*.png'))
        
        print(f"Processing {len(clean_files)} clean images...")
        for idx, img_path in enumerate(clean_files):
            img = cv2.imread(str(img_path))
            if img is not None:
                features = self.extract_features(img)
                X.append(features)
                y.append(0)  # Clean = 0
                if (idx + 1) % 10 == 0:
                    print(f"  {idx+1}/{len(clean_files)} clean images processed")
        
        # Load stego images
        stego_dir = os.path.join(dataset_dir, 'stego')
        stego_files = list(Path(stego_dir).glob('*.png'))
        
        print(f"Processing {len(stego_files)} stego images...")
        for idx, img_path in enumerate(stego_files):
            img = cv2.imread(str(img_path))
            if img is not None:
                features = self.extract_features(img)
                X.append(features)
                y.append(1)  # Stego = 1
                if (idx + 1) % 10 == 0:
                    print(f"  {idx+1}/{len(stego_files)} stego images processed")
        
        X = np.array(X)
        y = np.array(y)
        
        print(f"\n✓ Dataset loaded!")
        print(f"  Total samples: {len(X)}")
        print(f"  Clean: {np.sum(y == 0)}")
        print(f"  Stego: {np.sum(y == 1)}")
        print(f"  Features per sample: {X.shape[1]}")
        
        return X, y
    
    def train(self, X, y):
        """Train the model"""
        
        print("\nSplitting dataset (80% train, 20% test)...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"  Training samples: {len(X_train)}")
        print(f"  Testing samples: {len(X_test)}")
        
        print("\nTraining Random Forest model...")
        self.model.fit(X_train, y_train)
        
        print("✓ Training complete!")
        
        # Evaluate
        print("\n" + "="*60)
        print("MODEL EVALUATION")
        print("="*60)
        
        # Training accuracy
        train_pred = self.model.predict(X_train)
        train_acc = accuracy_score(y_train, train_pred)
        print(f"\nTraining Accuracy: {train_acc*100:.2f}%")
        
        # Testing accuracy
        y_pred = self.model.predict(X_test)
        test_acc = accuracy_score(y_test, y_pred)
        print(f"Testing Accuracy: {test_acc*100:.2f}%")
        
        # Classification report
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, 
                                   target_names=['Clean', 'Stego']))
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        print("\nConfusion Matrix:")
        print(cm)
        
        # Plot confusion matrix
        self.plot_confusion_matrix(cm, test_acc)
        
        # Feature importance
        self.plot_feature_importance()
        
        return train_acc, test_acc
    
    def plot_confusion_matrix(self, cm, accuracy):
        """Plot confusion matrix"""
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=['Clean', 'Stego'],
                   yticklabels=['Clean', 'Stego'])
        plt.title(f'Confusion Matrix (Accuracy: {accuracy*100:.2f}%)')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        plt.savefig('confusion_matrix.png', dpi=150)
        print("\n✓ Confusion matrix saved: confusion_matrix.png")
        plt.close()
    
    def plot_feature_importance(self):
        """Plot feature importance"""
        importances = self.model.feature_importances_
        
        # Feature names
        feature_names = []
        for ch in ['Blue', 'Green', 'Red']:
            feature_names.extend([
                f'{ch}_LSB_Entropy',
                f'{ch}_Chi2',
                f'{ch}_Chi2_pval',
                f'{ch}_H_Corr',
                f'{ch}_Hist_Mean',
                f'{ch}_Hist_Std'
            ])
        
        # Sort by importance
        indices = np.argsort(importances)[::-1][:10]  # Top 10
        
        plt.figure(figsize=(10, 6))
        plt.bar(range(10), importances[indices])
        plt.xticks(range(10), [feature_names[i] for i in indices], rotation=45, ha='right')
        plt.title('Top 10 Most Important Features')
        plt.ylabel('Importance')
        plt.tight_layout()
        plt.savefig('feature_importance.png', dpi=150)
        print("✓ Feature importance saved: feature_importance.png")
        plt.close()
    
    def save_model(self, filename='stego_model.pkl'):
        """Save trained model"""
        with open(filename, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"\n✓ Model saved: {filename}")
    
    def load_model(self, filename='stego_model.pkl'):
        """Load trained model"""
        with open(filename, 'rb') as f:
            self.model = pickle.load(f)
        print(f"✓ Model loaded: {filename}")


def main():
    print("="*60)
    print("DeepSeek: Dataset Creator & ML Model Trainer")
    print("="*60)
    
    print("\nChoose an option:")
    print("1. Create dataset from images")
    print("2. Train model on existing dataset")
    print("3. Both (create dataset + train)")
    
    choice = input("\nEnter choice (1/2/3): ").strip()
    
    if choice in ['1', '3']:
        print("\n" + "="*60)
        print("STEP 1: CREATE DATASET")
        print("="*60)
        
        input_dir = input("\nEnter path to folder with clean images: ").strip()
        
        if not os.path.exists(input_dir):
            print("❌ Directory not found!")
            return
        
        output_dir = input("Enter output directory for dataset (default: ./dataset): ").strip()
        if not output_dir:
            output_dir = './dataset'
        
        num_images_str = input("How many images to process? (press Enter for all): ").strip()
        num_images = int(num_images_str) if num_images_str else None
        
        print("\nCreating dataset...")
        creator = DatasetCreator(input_dir, output_dir)
        creator.process_images(num_images)
    
    if choice in ['2', '3']:
        print("\n" + "="*60)
        print("STEP 2: TRAIN MODEL")
        print("="*60)
        
        if choice == '2':
            dataset_dir = input("\nEnter dataset directory: ").strip()
            if not dataset_dir:
                dataset_dir = './dataset'
        else:
            dataset_dir = output_dir
        
        if not os.path.exists(dataset_dir):
            print("❌ Dataset directory not found!")
            return
        
        print("\nStarting training process...")
        trainer = StegoModelTrainer()
        
        # Load dataset
        X, y = trainer.load_dataset(dataset_dir)
        
        # Train model
        train_acc, test_acc = trainer.train(X, y)
        
        # Save model
        trainer.save_model('stego_model.pkl')
        
        print("\n" + "="*60)
        print("TRAINING COMPLETE!")
        print("="*60)
        print(f"Training Accuracy: {train_acc*100:.2f}%")
        print(f"Testing Accuracy: {test_acc*100:.2f}%")
        print("\nGenerated files:")
        print("  • stego_model.pkl (trained model)")
        print("  • confusion_matrix.png")
        print("  • feature_importance.png")
        print("\nNow copy 'stego_model.pkl' to your main project directory!")


if __name__ == "__main__":
    main()