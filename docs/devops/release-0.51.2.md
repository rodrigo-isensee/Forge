---
tipo: revisao-devops
contrato: 1
pedido: release-0.51.2
branch: melhoria/release-0.51.2
commit: 3848fcd47ddd9d77d27cee323af2fcb2f5082186
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-29
---
# Review de devops: release-0.51.2

Leva da 0.51.2 contra a `main` (`origin/main..3848fcd47`, PR 1970): 23 PRs depois da marca da 0.51.1 e a marca desta versão. Instância revisora, não a autora. Etapa E2.3.

afrouxamento real: não (nenhum workflow, script de publicação, `tests/config.json`, `tests/catraca.py` ou `hooks/hooks.json` mudou contra a `main`; os arquivos protegidos que mudaram pedem o rótulo do dono, sem afrouxar regra)

- ci: 3848fcd47ddd9d77d27cee323af2fcb2f5082186 verde

## Achados

- A1 (recomendado) docs/kanban/fechamento-0512.md:262 · a rodada da `main` cancelada só aparece na tabela de travas: nenhum passo depois do D4 a confere, nem diz reconhecer o prazo pela anotação `exceeded the maximum execution time of 45m0s` do job de cobertura. Acrescentar o passo.
- A2 (recomendado) skills/esperar-estado/envio-longo.md:51 · `fim=cancelada` manda achar a rodada que substituiu; na `main`, a cancelada pelo prazo da cobertura não tem substituta. Dizer esse caso: conferir os jobs pela anotação e pelo resultado dos outros.
- A3 (recomendado) .github/workflows/ci.yml:210 · a cobertura estourou os 45 min na `main` da 0.51.1 (run 52549412445) e não entregou o número; as 6 últimas rodadas da `main` terminaram `cancelled`. Anterior a esta leva: abrir cartão (mais prazo, dividir ou tirar).
- A4 (recomendado) scripts/preparar-estacao.sh:1 · `actionlint` e `zizmor` não estão na estação. Nenhum workflow mudou contra a `main`; instalar.

## Detalhes

Aprovado: não achei defeito que quebre quem atualiza ou perca dado na publicação, na promoção ou na volta.

CI do head (`gh pr checks 1970`, run 52567294702): concluídos e verdes, fora o status pendente de parecer. Os jobs que não se aplicam a PR aparecem como pulados. Suíte e mutação não rodaram aqui.

### Os 23 PRs juntos
- Contados 23 merges entre a `main` e o head, mais o commit da marca.
- Merge simulado com `origin/main` e com `origin/homolog`: limpo, com a árvore igual à do head. A `main` e a `homolog` têm a mesma árvore.
- Contra a `main` não mudam `.github/`, `Dockerfile*`, `compose*`, IaC, `scripts/` nem `templates/projeto/.github`. Em `templates/projeto/` muda só um modelo de parecer.
- Instalação: nos dois `plugin.json` muda só a versão. O job de instalação do CI está verde no head.
- `bin/forge-testes` e `bin/forge-mutante` mudam o plano local e o código de saída no prazo estourado; não mudam o que o workflow chama nem como publica.
- A combinação das mudanças em `bin/forge-copia`, `bin/forge-fechar` e `hooks/` tem como prova a suíte do CI neste head.
- Proteção lida (rulesets de `homolog` e `main`): exigem `bateria`, `bateria (python 3.14)` e `catraca`. Nada a alterar pelo dono.
- Tempo: partes da suíte de 4 min 53 s a 8 min 58 s (0.51.1: de 4 min 14 s a 7 min 37 s), rodada inteira em 11 min 16 s. A parte mais lenta subiu 18%, abaixo do gatilho de 20%.

### Regras afrouxadas na versão
| Regra | PR | Afrouxamento |
|---|---|---|
| nenhuma | - | nenhum dos 23 PRs afrouxa, pelo que li do conjunto e pelos pareceres de cada um, como o roteiro os resume |

À parte, sem contar como afrouxamento:

| Item | PRs | Situação |
|---|---|---|
| Arquivos protegidos mudados | #1920, #1923, #1928, #1931, #1948, #1950, #1951, #1962 | pedem o rótulo do dono na `homolog` e na `main`; são os oito com rótulo na lista do corpo da `main` |
| Formas de `git config` antes recusadas passam | #1948 | a opção desconhecida conta como gravação; declarado no corpo |

A catraca não rodou aqui: valem o check do PR (contra a `develop`, verde) e a medida do roteiro contra a `main`, a refazer no commit da promoção.

### A versão publica sozinha neste head
Não neste head: o PR é para a `develop`, e o `release.yml` só roda no push da `main`. Depois do merge do dono na `main`, publica sozinha: os dois `plugin.json` em 0.51.2, seção `## [0.51.2]` presente, sem fragmento pendente, tag `v0.51.2` ausente no remoto e `release.yml` sem mudança. `scripts/conferir-release.py --base origin/main`: passa. As notas começam por `### Adicionado`, então a release sai sem a marca "sem guarda".

O `release.yml` é um workflow à parte: a cobertura cancelada no CI da `main` não segura a publicação. Ele dispensa a suíte só com a prova do push da `develop` na mesma árvore; sem ela, roda as dez partes (15 min cada) e publica depois.

### Promoção
Os passos das seções 3 a 7 do roteiro conferem com os workflows, o hook e a proteção lidos:
- `promocao/0.51.2` no commit do merge do PR 1970 na `develop`, PR para a `homolog`, depois `homolog` para a `main`, rótulo e merges do dono.
- `gh pr ready homolog`: o `hooks/parecer.py` desta leva libera branch de integração antes de olhar o resultado gravado; o #1923 não atrapalha o passo 31.
- Catraca vermelha no PR da `main`: a API devolve 355 execuções `pull_request` da `homolog`, acima das 300 que a catraca lê. A explicação da seção 5 confere.

`scripts/promover-homolog.py --conferir-ref` no head, só leitura: passam os pareceres já trazidos (69), a versão, o `CHANGELOG` e a retro dos erros. Para no que ainda falta: os pareceres desta leva. O corpo do PR da marca precisa da linha `teto: excedido`.

### Volta para a 0.51.1
- Uma máquina: `forge voltar-versao`, na pasta de um projeto e fora do Claude Code. Ela volta à versão instalada antes do `forge atualizar`, e o roteiro diz isso: chega à 0.51.1 só quem estava nela. Quem pular da 0.51.0 para a 0.51.2 volta à 0.51.0.
- Todos: reverter na `main` pelo fluxo e publicar a versão seguinte, como diz o corpo do PR da `main`. O `release.yml` pula tag que já existe, então a versão nova é obrigatória. A tag `v0.51.1` existe no remoto.
- Sem migração nova: não vi dado gravado pela 0.51.2 que a 0.51.1 precise desfazer. Não ensaiado.

### Rodada da `main` da 0.51.1
Terminou `cancelled` só pelo job de cobertura, que passou dos 45 min (anotação do próprio job). O roteiro diz que não é falha (seção 7, linha 8), mas reconhecê-la depende de quem lê: A1 e A2.

### Limites
Não ensaiados: `forge atualizar`, `forge voltar-versao`, a promoção e a publicação. Nenhum rótulo, merge, tag ou release foi feito.

## Custo e rollback
Repositório público, sem recurso novo nem minuto pago (`R-CUSTO`). Volta: seção "Volta para a 0.51.1".
