---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: f3c25206fd846186317c4f7dbef2d4c3d1bb7433
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-22
---
# Review de devops: v049 (PR 1658, P2c da cópia leve: `forge-copia deps --selar` promove a espera; revalidação da volta 1, E1.3359)

- ci: f3c25206fd846186317c4f7dbef2d4c3d1bb7433 verde

## Achados
- A1 (recomendado) bin/forge-copia:838 · morte antes do rename da âncora prende a chave até o P4: após o passo 1 sai "ilegível (FileExistsError)"; após o 2 o selar cala e a cópia diz "já tem modelo ou âncora". Cortado da volta 1 para um segundo PR (corpo do PR); retomada nos Detalhes.

## Detalhes
Aprovado. Revalidação só do delta `32fb100f1..f3c25206f` fora dos pareceres. O diff não toca `.github/`, Dockerfile, compose nem IaC; não afrouxa: só acrescenta recusa.

- **A2 anterior: fechado.** O "Critério de reversão" do PR agora diz que reverter só para as promoções novas e dá a volta, conferida contra o código:
  1. âncora `<estado>/deps/<chave>.manifesto`: o `do_modelo` exige modelo e âncora, então sem ela toda cópia nova instala a própria;
  2. modelo `<casa>/deps/<chave>`: com a âncora já apagada, libera a chave para espera nova (guardar na espera recusa se qualquer dos dois existe);
  3. marca `<estado>/deps/<chave>.uso`: o uso do modelo não a lê, e o `promover` a recria.

  Parar depois de qualquer passo é seguro. `<estado>` confere com `estado()`. Não há migração de dado.
- **`modelo.ausentes` (`stacks/node-react/instalar.json`).** JSON válido; os testes do diff usam o arquivo real (`tests/test_forge_copia_deps.py:564`). As duas plataformas declaradas seguem o formato `<sysname>-<machine>` da chave. Fora delas a tabela fica vazia e só a sobra não citada é aceita; em musl o opcional glibc ausente recusa. Nos dois casos a falha é segura: não há modelo e a cópia instala a própria. Sem o campo, o `conferir_espera` recusa. Os nomes do gerenciador de pacotes ficam na stack (ADR 0001).
- **Operação.** Muda o que o `--selar` recusa, não onde roda, o rc, a trava nem a ordem da promoção. O resto do parecer anterior (commit `5e5204a07`: tabela por passo, rodar fora do sandbox, P4 antes do P3) segue valendo.
- **Retomada do A1** (fora do sandbox, sem outra limpeza, só a chave citada): morte após o passo 1, apagar `<estado>/deps/<chave>.manifesto.novo`; após o passo 2, apagar a `.novo` e `<casa>/deps/<chave>`. A próxima cópia com `--instalar` recria a espera.
- **Ferramentas e provas.** CI do head (run 51072537610, tentativa 1, `headSha` f3c25206f): `success`; pendente só `bateria (espera parecer)`. Local: `tests.test_forge_copia_deps`, 89 testes, OK. Os mutantes ficaram por conta do CI. `actionlint` e `docker build` não se aplicam ao diff.

## Custo e rollback
Sem job, imagem, dependência ou serviço novo (`R-CUSTO`). Disco: a promoção é um rename; esperas recusadas, agora também as incompletas, ocupam disco e a chave até o P4. A volta está nos Detalhes e no corpo do PR.
