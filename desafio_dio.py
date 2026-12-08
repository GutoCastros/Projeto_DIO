import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import shap
from sklearn.model_selection import (train_test_split,StratifiedKFold,GridSearchCV)
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (classification_report,confusion_matrix,precision_score,recall_score,f1_score,roc_auc_score,average_precision_score,RocCurveDisplay,PrecisionRecallDisplay,precision_recall_curve)
from IPython.display import display
import warnings
warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid")
RANDOM_STATE = 42

url = "https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv"

df = pd.read_csv(url)

print("Dimensões da base:", df.shape)
display(df.head())
df.info()

display(df.describe())

print("\nValores ausentes:")
print(df.isnull().sum().sum())

print("\nRegistros duplicados:")
print(df.duplicated().sum())

print("Distribuição da variável Class:")

display(df["Class"].value_counts())

print("\nProporção das classes:")

display(
    df["Class"].value_counts(normalize=True) * 100
)

plt.figure(figsize=(8, 5))

sns.countplot(
    data=df,
    x="Class",
    hue="Class",
    palette=["steelblue", "tomato"],
    legend=False
)

plt.title("Distribuição de transações")
plt.xlabel("Classe (0 = Normal | 1 = Fraude)")
plt.ylabel("Quantidade")

plt.show()
df["Amount_log"] = np.log1p(df["Amount"])
df = df.drop(columns=["Amount"])

display(df.head())

X = df.drop(columns=["Class"])
y = df["Class"]

print("Formato de X:", X.shape)
print("Formato de y:", y.shape)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=y
)

print("Treino:", X_train.shape)
print("Teste:", X_test.shape)

print("\nProporção de fraude no treino:")
print(y_train.mean())

print("\nProporção de fraude no teste:")
print(y_test.mean())


X_fit, X_val, y_fit, y_val = train_test_split(
    X_train,
    y_train,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=y_train
)

modelo_lr = Pipeline([
    ("scaler", StandardScaler()),
    ("modelo", LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=RANDOM_STATE
    ))
])

modelo_rf = Pipeline([
    ("scaler", StandardScaler()),
    ("modelo", RandomForestClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=RANDOM_STATE,
        n_jobs=-1
    ))
])

scale_pos_weight = (
    (y_fit == 0).sum() / (y_fit == 1).sum()
)

modelo_xgb = Pipeline([
    ("scaler", StandardScaler()),
    ("modelo", XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        scale_pos_weight=scale_pos_weight,
        eval_metric="logloss",
        random_state=RANDOM_STATE,
        n_jobs=-1
    ))
])


modelos = {
    "Regressão Logística": modelo_lr,
    "Random Forest": modelo_rf,
    "XGBoost": modelo_xgb
}

resultados = []

for nome, modelo in modelos.items():

    print(f"Treinando: {nome}")

    modelo.fit(X_fit, y_fit)

    y_pred = modelo.predict(X_val)

    resultados.append({
        "Modelo": nome,
        "Precisão": precision_score(y_val, y_pred, zero_division=0),
        "Recall": recall_score(y_val, y_pred, zero_division=0),
        "F1-score": f1_score(y_val, y_pred, zero_division=0)
    })

resultados_df = pd.DataFrame(resultados)

display(
    resultados_df.sort_values(
        by="Recall",
        ascending=False
    )
)


for nome, modelo in modelos.items():

    print("\n" + "=" * 60)
    print(nome)
    print("=" * 60)

    y_pred = modelo.predict(X_val)

    print(
        classification_report(
            y_val,
            y_pred,
            target_names=["Normal", "Fraude"],
            zero_division=0
        )
    )


y_pred_xgb = modelo_xgb.predict(X_val)

cm = confusion_matrix(y_val, y_pred_xgb)

plt.figure(figsize=(6, 5))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["Normal", "Fraude"],
    yticklabels=["Normal", "Fraude"]
)

plt.xlabel("Previsão")
plt.ylabel("Valor real")
plt.title("Matriz de Confusão - XGBoost")

plt.show()


plt.figure(figsize=(8, 6))

for nome, modelo in modelos.items():

    y_prob = modelo.predict_proba(X_val)[:, 1]

    precision, recall, _ = precision_recall_curve(
        y_val,
        y_prob
    )

    plt.plot(
        recall,
        precision,
        label=nome
    )

plt.xlabel("Recall")
plt.ylabel("Precisão")
plt.title("Curva Precision-Recall")

plt.legend()
plt.show()

plt.figure(figsize=(8, 6))

for nome, modelo in modelos.items():

    y_prob = modelo.predict_proba(X_val)[:, 1]

    RocCurveDisplay.from_predictions(
        y_val,
        y_prob,
        name=nome,
        ax=plt.gca()
    )

plt.title("Comparação das curvas ROC")
plt.show()

for nome, modelo in modelos.items():

    y_prob = modelo.predict_proba(X_val)[:, 1]

    print(nome)

    print(
        "ROC-AUC:",
        round(roc_auc_score(y_val, y_prob), 4)
    )

    print(
        "PR-AUC (Average Precision):",
        round(average_precision_score(y_val, y_prob), 4)
    )

    print("-" * 40)


probabilidades = modelo_xgb.predict_proba(X_val)[:, 1]

limiares = [0.5, 0.4, 0.3, 0.2, 0.1]

resultados_limiares = []

for limite in limiares:

    previsoes = (
        probabilidades >= limite
    ).astype(int)

    resultados_limiares.append({
        "Limiar": limite,
        "Precisão": precision_score(
            y_val, previsoes, zero_division=0
        ),
        "Recall": recall_score(
            y_val, previsoes, zero_division=0
        ),
        "F1-score": f1_score(
            y_val, previsoes, zero_division=0
        )
    })

limiares_df = pd.DataFrame(resultados_limiares)

display(limiares_df)

plt.figure(figsize=(9, 5))

plt.plot(
    limiares_df["Limiar"],
    limiares_df["Recall"],
    marker="o",
    label="Recall"
)

plt.plot(
    limiares_df["Limiar"],
    limiares_df["Precisão"],
    marker="o",
    label="Precisão"
)

plt.plot(
    limiares_df["Limiar"],
    limiares_df["F1-score"],
    marker="o",
    label="F1-score"
)

plt.xlabel("Limiar de decisão")
plt.ylabel("Métrica")
plt.title("Impacto do limiar nas métricas")

plt.legend()
plt.gca().invert_xaxis()
plt.show()


param_grid = {
    "modelo__n_estimators": [100, 200],
    "modelo__max_depth": [10, 20, None],
    "modelo__min_samples_split": [2, 5],
    "modelo__class_weight": ["balanced", "balanced_subsample"]
}

cv = StratifiedKFold(
    n_splits=3,
    shuffle=True,
    random_state=RANDOM_STATE
)

grid_search = GridSearchCV(
    estimator=modelo_rf,
    param_grid=param_grid,
    scoring="recall",
    cv=cv,
    n_jobs=-1,
    verbose=1
)

grid_search.fit(X_fit, y_fit)

print("Melhores parâmetros:")
print(grid_search.best_params_)

print("\nMelhor recall médio na validação cruzada:")
print(grid_search.best_score_)


melhor_rf = grid_search.best_estimator_

y_pred_rf = melhor_rf.predict(X_val)

print(
    classification_report(
        y_val,
        y_pred_rf,
        target_names=["Normal", "Fraude"],
        zero_division=0
    )
)


# Recuperando o modelo interno do Pipeline
modelo_arvore = modelo_xgb.named_steps["modelo"]

# Transformando os dados com o scaler já treinado
X_val_scaled = modelo_xgb.named_steps["scaler"].transform(X_val)

# Convertendo para DataFrame para preservar os nomes
X_val_scaled = pd.DataFrame(
    X_val_scaled,
    columns=X_val.columns,
    index=X_val.index
)

# Selecionando uma amostra para acelerar a explicação
X_shap = X_val_scaled.sample(
    n=min(500, len(X_val_scaled)),
    random_state=RANDOM_STATE
)


explainer = shap.TreeExplainer(modelo_arvore)

shap_values = explainer.shap_values(X_shap)

shap.summary_plot(
    shap_values,
    X_shap,
    show=True
)


importancias = pd.DataFrame({
    "Variável": X_shap.columns,
    "Importância SHAP": np.abs(shap_values).mean(axis=0)
})

importancias = importancias.sort_values(
    by="Importância SHAP",
    ascending=False
)

display(importancias.head(15))

plt.figure(figsize=(10, 6))

sns.barplot(
    data=importancias.head(15),
    x="Importância SHAP",
    y="Variável",
    color="steelblue"
)

plt.title("15 variáveis mais importantes segundo SHAP")
plt.show()


# Escolhendo uma transação da amostra
indice = 0

explicacao = shap.Explanation(
    values=shap_values[indice],
    base_values=explainer.expected_value,
    data=X_shap.iloc[indice].values,
    feature_names=X_shap.columns.tolist()
)

shap.plots.waterfall(explicacao)


# Definindo o limiar escolhido após analisar a validação
limiar_final = 0.3

# Recalculando o peso usando todo o conjunto de treino
peso_final = (
    (y_train == 0).sum() / (y_train == 1).sum()
)

modelo_final = Pipeline([
    ("scaler", StandardScaler()),
    ("modelo", XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        scale_pos_weight=peso_final,
        eval_metric="logloss",
        random_state=RANDOM_STATE,
        n_jobs=-1
    ))
])

modelo_final.fit(X_train, y_train)


probabilidades_teste = modelo_final.predict_proba(X_test)[:, 1]

previsoes_teste = (
    probabilidades_teste >= limiar_final
).astype(int)

print("Relatório final:")

print(
    classification_report(
        y_test,
        previsoes_teste,
        target_names=["Normal", "Fraude"],
        zero_division=0
    )
)

print("ROC-AUC:",
      roc_auc_score(y_test, probabilidades_teste))

print("Average Precision:",
      average_precision_score(y_test, probabilidades_teste))

print("Recall:",
      recall_score(y_test, previsoes_teste))

print("Precisão:",
      precision_score(y_test, previsoes_teste))

print("F1-score:",
      f1_score(y_test, previsoes_teste))

cm = confusion_matrix(y_test, previsoes_teste)

plt.figure(figsize=(6, 5))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["Normal", "Fraude"],
    yticklabels=["Normal", "Fraude"]
)

plt.title("Matriz de Confusão - Modelo Final")
plt.xlabel("Previsão")
plt.ylabel("Realidade")

plt.show()

resultados_finais = pd.DataFrame({
    "Métrica": [
        "Precisão",
        "Recall",
        "F1-score",
        "ROC-AUC",
        "Average Precision"
    ],
    "Resultado": [
        precision_score(y_test, previsoes_teste),
        recall_score(y_test, previsoes_teste),
        f1_score(y_test, previsoes_teste),
        roc_auc_score(y_test, probabilidades_teste),
        average_precision_score(y_test, probabilidades_teste)
    ]
})

display(resultados_finais)

resultados_finais.to_csv(
    "resultados_modelo.csv",
    index=False
)

