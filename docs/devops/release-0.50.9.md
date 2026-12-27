---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.9
branch: melhoria/release-0.50.9
commit: a5e93b0ab244345f48caccf2b3c6822962d31315
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-27
---
# Review de devops: release-0.50.9

Leva da 0.50.9 contra a `main` (60876cdca..a5e93b0ab): os 23 PRs depois da marca da 0.50.8 e a marca desta versão (#1838).

afrouxamento real: sim

- ci: a5e93b0ab244345f48caccf2b3c6822962d31315 verde

## Achados

- A1 (recomendado) .github/workflows/release.yml:5 · dois testes da limpeza falham de vez em quando. Sem o push da develop verde na marca, o release roda a suíte inteira na main e a falha pode segurar a publicação. Antes do merge na main, confira esse run verde.
- A2 (recomendado) bin/forge_versoes.py:719 · a volta troca o plugin no escopo do usuário, ou seja, para todos os projetos da máquina; o corpo do PR da main diz "Um projeto". Dizer que só os arquivos voltados são de um projeto.
- A3 (recomendado) .github/workflows/release.yml:1 · `actionlint` e `zizmor` não estão na estação. A leva não muda workflow, então nada ficou sem leitura; instalar por `scripts/preparar-estacao.sh`.

## Detalhes

Aprovado: não achei defeito que quebre quem atualiza ou perca dado na publicação, na promoção ou na volta. O #1836 e o #1837 ficam para a 0.51.0 por ordem do dono e não são cobrados aqui.

### Os 23 PRs juntos
- A leva não muda `.github/`, `.githooks/`, `docs/regras/`, `tests/config.json`, `tests/catraca.py`, `Dockerfile*`, `compose*` nem IaC. O parecer existe porque a promoção o exige.
- Muda `hooks/` (#1807): o prazo do hook de parecer passa de 10 para 45 s em `hooks/hooks.json`, e o hook continua registrado.
- O que o CI executa e mudou: `scripts/suite-paralela.py` (#1742) e `scripts/promover-homolog.py` (#1827 e #1807).
- Merge simulado com `origin/main` e com `origin/homolog`: limpo, com a árvore igual à do head (3da8cc3f). A árvore das duas é a mesma entre si, a da 0.50.8, então nada foi feito direto nelas.
- Run 52113848133, do head: partes da suíte de 4 min 31 s a 9 min 10 s, run de cerca de 10 min (na 0.50.8: 3 min 47 s a 8 min, cerca de 9 min). Alta abaixo de 20%.

### Regras afrouxadas na versão
| Regra | PR | Afrouxamento |
|---|---|---|
| Conferência da árvore nos testes | #1742 | deixa de reprovar nas nove situações listadas no PR; mudança em arquivo segue reprovando. Ordem do dono de 26/12 18:14 |
| `R-CONFORMIDADE` | #1807 | o agente passa a tirar do rascunho o PR de promoção para a homolog, com a conferência aprovada; o merge segue recusado. Ordem de 25/12 22:14 |
| `COPIA-LIMPAR-PYCACHE` | #1824 | os seis registros de `.forge/run/` deixam de segurar a cópia terminada. Decisão de 26/12 12:53 |
| `COPIA-LIMPAR-PYCACHE` | #1832 | rascunho igual a arquivo já enviado deixa de segurar a cópia terminada. A mesma decisão |

Base: os corpos dos PRs, o registro do fechamento e a catraca. O diff dos PRs não foi relido um a um aqui; cada um tem parecer próprio.

### A versão publica sozinha neste head
Sim, no push da `main`. Os dois `plugin.json` em 0.50.9, seção `## [0.50.9]` presente (cerca de 10 mil caracteres, dentro do limite das notas), `changelog.d/` só com o README, tag `v0.50.9` ausente no remoto e `release.yml` sem mudança. As notas começam por `### Adicionado`, então a release sai sem a marca "sem guarda".

A suíte é dispensada no `release.yml` se o run de push da `develop` sobre o merge do #1838 terminar verde. No run 52110347041, da base, a primeira tentativa falhou nos dois testes instáveis e a segunda passou (A1). Até o run da marca acabar, nada mais entra na `develop`.

### Promoção e volta
O corpo da marca não as descreve. Estão ditas certo nos corpos preparados (`corpo-promocao-0.50.9.md`, `corpo-main-0.50.9.md`) e no roteiro da área de controle, salvo o A2.
- Promoção: `promocao/0.50.9` no commit de merge do #1838 na `develop`, depois `homolog` -> `main`. O rótulo do dono é pedido nos dois, com `R-CONFORMIDADE` no título. A atualização da cópia vigente antes da promoção funciona, porque ela segue a `origin/develop`.
- Volta: `forge voltar-versao`, num terminal fora do Claude Code. Para todos, reverter na `main` pelo fluxo e publicar a 0.51.0; o `release.yml` pula tag que já existe, então a versão nova é obrigatória.
- Cópia que depende da base compartilhada: a volta não toca a base, e a 0.50.8 não a apaga (está entre os nomes que a varredura nunca solta). A cópia segue lendo os objetos pelo caminho gravado nela. Em projeto com origin fora do GitHub, a 0.50.8 não atualiza a base nem a usa em cópia nova: gasta mais disco, sem perda. O aviso de não desligar a base com cópias vivas está no corpo do PR da main.
- As pastas de dependências criadas pela 0.50.9 ficam no disco depois da volta; a 0.50.8 já tem o `deps --selar`.

### Ferramentas e limites
`tests/catraca.py --modo regras --base origin/main` no head: as mesmas sete violações `R-CONFORMIDADE` e os mesmos 13 testes com valor esperado trocado que os corpos listam, com o motivo de cada um; os diffs desses testes não foram relidos aqui.

`shellcheck` limpo em `bin/forge-fechar`, `bin/forge-init`, `bin/forge-salvar`, `bin/forge-desfazer`, `scripts/jarvis` e `scripts/jarvis-forge`. `actionlint` e `zizmor` ausentes (A3). Suíte e mutação não rodaram aqui; a prova é o CI do head. A atualização e a volta entre a 0.50.8 e a 0.50.9 não foram ensaiadas: o que está acima sobre a volta foi lido no código.

## Custo e rollback
Nenhum recurso pago nem serviço novo (`R-CUSTO`); repositório público, runners padrão. Volta: a descrita acima; sem migração nova.
