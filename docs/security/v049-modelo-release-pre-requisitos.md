---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-modelo-release-pre-requisitos
commit: 54ec6606cc91438625b6459342c790025ceee310
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1252, PR 1375, BRIEF-RELEASE-PRE-REQUISITOS-DA-MARCA, fatia do modelo)

Diff ac420853..54ec6606, classe C: `scripts/abrir-pedido-release.py`, `tests/test_abrir_pedido_release.py`, `tests/mutantes/v049-modelo-release-pre-requisitos.json`, `changelog.d/v049-modelo-release-pre-requisitos.md`. Primeira rodada.

- ci: 8a9cac41171fb6434bb4001231a4aad636738dfd verde (o head do PR: 54ec6606 mais os pareceres de review e QA, só em `docs/`; "árvore já provada na develop" e a suíte 10/10 verdes)

## Gatilhos
Gatilhos: controles do Forge (caminho sensível da catraca `scripts/abrir-pedido-release.py`; guarda C-2 do TEXTO em `tests/test_reval_delta.py`, conferida sem mudança).

## Sondas

## Detalhe dos achados
Sem achado de segurança.

**A1, texto que promete controle inexistente.** Cada pré-requisito novo de `scripts/abrir-pedido-release.py:59-66` tem a conferência na fonte: a retro em `scripts/promover-homolog.py:190-204` (`conferir_retro_de_erros`, falha fechada), chamada pelo `conferir_ref` (`:207-218`), que é o 1c do `bin/forge-fechar` (`bin/forge-fechar:6`); `## [{v}]`, `## [Não publicado]` vazio e `changelog.d/` sem fragmento em `conferir_versao` (`:144-166`); a versão menor para em `:151`. Nada a mais foi prometido. Observação fora do diff: com versão igual à da homolog o `conferir_ref` não trata o commit como release e pula a retro (`:217`); no pedido da release a marca da {v} já está na develop, então o texto "maior que a da homolog" descreve o caso real. Sem caminho de ataque novo.

**A2, `.format` e injeção.** `texto_do_pedido` (`:111-112`) só recebe `{v}` validado por `VERSAO.fullmatch` (`:117`, dígitos ASCII), `{dep}` por `PEDIDO.fullmatch` (`:125`), a data e a janela já revisada no PR 1361. O texto novo usa só `{v}`; os colchetes de `## [Não publicado]` não são campo do `.format`. Nenhuma entrada externa nova.

**A3 e A4.** A gravação com `O_EXCL | O_NOFOLLOW` (`:130`) e a validação da versão não mudaram; `test_ataque_2_*` e `test_ataque_3_*` seguem verdes.

**Guarda `test_reval_delta`.** Em 16a24a4f a E3.1 citava `docs/retrospectivas/` e a guarda caía (1 falha, reproduzido); em 54ec6606 a citação aponta para a E2.5 e a contagem de `("scripts/abrir-pedido-release.py", "docs/retrospectivas/")` (`tests/test_reval_delta.py:152`) fica em 3, sem afrouxar a guarda.

**Teste e mutantes.** O teste novo, rodado contra o script da base ac420853, cai com 7 falhas (reproduzido); no head, `tests.test_abrir_pedido_release` e `tests.test_reval_delta` dão 23 testes OK. Os três mutantes de `tests/mutantes/v049-modelo-release-pre-requisitos.json` (um por pré-requisito da E3.1: retro, fragmentos e versão, em `scripts/abrir-pedido-release.py:63-66`), refeitos à mão (cada `de` ocorre uma vez, troca por `para`, teste declarado): os três morrem (1, 4 e 1 falhas).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e da fonte do 1c, o teste novo na base e no head, a guarda `test_reval_delta` nos dois commits, mutantes à mão. Varredura de segredos e SAST não rodaram (ferramentas fora do PATH); o diff é só texto fixo de modelo e teste.
