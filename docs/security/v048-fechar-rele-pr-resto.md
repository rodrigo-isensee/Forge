---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-rele-pr-resto
commit: f82cd495d828cfb9307eba5c8d7acca911783b65
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.724, PR 1051, 1ª rodada, E14.702)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-fechar, o fechador que abre e mescla PR)

Escopo lido: o diff inteiro de `b8a052cd..f82cd495` (6 arquivos; 4 linhas de código em `bin/forge-fechar`).

## Achados

## Sondas

## Detalhe dos achados
Sem achado de segurança. O que foi conferido:

- `bin/forge-fechar:1849-1851` (passo 1c do `--dry-run`): sem a `refs/remotes/origin/homolog` local, o fechar agora para com `die` (código 1) antes do `--conferir-ref`, em vez de chamar o promover contra o texto `ausente`. A mudança só aperta: falha fechada, num modo que não abre nem mescla nada; a mensagem não interpola entrada externa. Nenhum outro uso de `homolog_dry` dependia do valor `ausente` (o recorte de 12 caracteres só roda depois do rev-parse bem-sucedido).
- `bin/forge-fechar:1949`: o comando sugerido leva a substituição `git remote get-url origin` escapada dentro de aspas duplas, então o `die` imprime o texto literal, sem expansão no fechar; `arvore_lock` e `ref` já estavam na mensagem e vêm da própria cópia. O comando sugerido é o que o `bin/forge-copia` aceita (`--origem` obrigatório no clone; `--d2` sem `--branch`, `bin/forge-copia:6,357,364,394`). Quem o copia roda só um `git remote get-url` da própria cópia: sem caminho de ataque.
- Testes: o `setUp` de `tests/test_fechar.py:240-242` passa a criar a `origin/homolog` local; os testes de ausência a apagam (`sem_homolog_local`; `tests/test_fechar_gh_versao.py:54,61`), então a cobertura da busca que falha continua valendo, não é mascarada.

Provas próprias neste head:
- Mutantes: `bin/forge-mutante tests/mutantes/v048-fechar-rele-pr-resto.json` na cópia de revisão: `rev=f82cd495d828`, `RR1 · morreu · bin/forge-fechar:1851`, `RR2 · morreu · bin/forge-fechar:1947`, rc 0.
- Testes novos e o módulo `tests.test_fechar_gh_versao`: 11 testes, OK.
- CI do PR (run 46411812204, headSha f82cd495, evento pull_request): todos os checks exigidos em `pass`, suíte 5/5 e instalação incluídas; só `bateria (espera parecer)` pendente, à espera dos pareceres.

Proveniência dos logs do autor (ponto pedido pelo brief): o log de mutação montado à mão (linha `head=f82cd495...` acrescentada) não é deste PR: o corpo é a execução de outro pedido (`pedido=v048-catraca-rotulo-so-afrouxa rev=968a3c9d512a`, mutantes RSA1 a RSA10 em `tests/catraca.py`). Ele não prova RR1 nem RR2; a prova vale pela execução própria acima. O log de pronto (testes afetados, 1170 testes, rc 0, das 08:22 às 08:41, depois do commit das 07:42) é coerente com este diff (módulos `test_fechar*` e catraca por tocar `bin/`), mas nada nele amarra o head; a suíte que vale é o CI do head, verde. Não vira achado: o defeito está na evidência fora da branch, não no código revisado; vai ao Jarvis no relatório.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `bin/forge-mutante`, testes da biblioteca padrão, consulta ao CI do PR. Sem varredura de segredos nesta rodada (o diff não traz credencial nem configuração).
