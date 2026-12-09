---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-corpus-hooks-tipos-reais
commit: f993567e59bd639b39a57ec7cbcc3db366a800b5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1118, PR 1352, cartão CORPUS-HOOKS-COM-TIPOS-REAIS)

- ci: f993567e59bd639b39a57ec7cbcc3db366a800b5 verde (todos os checks do head em `pass`, instalação inclusa; só `bateria (espera parecer)` pendente, que depende deste parecer)

Delta lido contra a base 684ba709: `tests/test_corpus_tipos_reais.py` (novo, 213 linhas) e `changelog.d/v049-corpus-hooks-tipos-reais.md` (2 linhas). Nenhum hook, regra, `tests/config.json`, invariante ou workflow muda: não afrouxa regra.

## Gatilhos
Gatilhos: corpus tirado de transcritos reais versionado no repositório (dado pessoal, segredo, neutralidade)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O corpus (`tests/test_corpus_tipos_reais.py:40-130`) foi lido linha a linha, registro a registro (66 registros: 27 soltos, com `queue-operation` duas vezes, 30 de `attachment` e 9 de `system`; o PR e o brief dizem 65, diferença de contagem sem efeito de segurança):

- **Dado pessoal e identidade:** nenhum nome, e-mail ou conta real; `accountUuid`/`organizationUuid` são `conta`/`org` (`:50`, `:107`); os UUIDs são o padrão zerado `00000000-0000-4000-8000-...` (`:40-42`); `sessionId`, `bridgeSessionId`, `leafUuid` e `taskId` são valores fictícios.
- **Segredo e token:** nenhum; `credential` é o rótulo `login` (`:53`), sem chave, cabeçalho nem JWT; o varrimento por padrões (`sk-`, `ghp_`, `eyJ`, hex de 20+ caracteres, `token`) não achou nada.
- **Caminho de máquina:** só `/projeto/...` e `docs` (`:66`, `:94-112`); nenhum `/home`, `/root`, `/Users`, `/workspaces` nem diretório temporário real.
- **URL privada:** só `https://example.invalid/...` (`:63`, `:72`, `:99`), domínio reservado; `prRepository` é `dono/repo`.
- **Conteúdo de conversa:** os textos (`pergunta copiada`, `resumo da sessão`, `lembrete`, `R-BRIEF: aviso`) são neutros; os literais em inglês (`Conversation compacted`, `/remote-control is active`, `Compacted while idle`, `repl_main_thread`, `restored_owner_mismatch`) são rótulos do próprio cliente, não do usuário.
- **Neutralidade:** `termos_achados` de `tests/neutralidade.py` contra `termos_proibidos_hash` deu vazio no teste e no fragmento do changelog; `forge:jarvis` e os IDs de regra são da própria fábrica.
- **Cada tipo prova algo:** `test_cada_tipo_em_toda_fresta_da_rodada_nao_muda_a_volta` compara, por subcaso, a volta com o tipo em toda fresta contra a volta de base (cala `[]` e volta `VOLTA_SEM_RECIBO`), e a base é conferida antes (`:189`); o caso em subprocesso (`:198-209`) roda o hook real com ambiente limpo, `-I` e HOME temporário, sem rede nem escrita fora do `mkdtemp`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, varrimento por padrões, `tests/neutralidade.py` com a lista de `tests/config.json`, e o teste novo rodado sozinho na cópia própria (3 testes, OK). Lacuna: o varredor de segredos da skill não está no PATH do ambiente (não instalado; `R-CUSTO`).
