---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promover-nome-com-acento
commit: 113d408da4bf213ba2c74af4ee2f36a49eda1bf0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052 E900.1003 (PR 1995), etapa E900.1012

## Achados
- A1 (recomendado) scripts/promover-homolog.py:281 · Fragmento `.MD` para a promoção, mas o comando sugerido (`bin/forge-changelog release`) só junta `*.md`: reproduzido, sai com 1 e o arquivo fica. Sugestão: a mensagem pedir antes a troca da extensão para `.md`.

## Parecer
Aprovado. A promoção confere todo parecer e todo fragmento novo ou alterado da leva pelo nome como está no disco.

- **As duas listas:** a de pareceres (`git diff`) e a de fragmentos (`git ls-tree`) passam por `nomes_md`, que lê com `-z` e usa o `nomes_z` do `forge-check`, sem duplicar mecanismo. Não há outra lista de arquivos no script.
- **Nome fora do UTF-8:** o byte fica no nome, o arquivo abre e é conferido; na mensagem, sai com escape, numa linha só.
- **Item que não se lê:** para a promoção e diz o nome; antes, numa pasta de documento livre, ficava fora da conta.
- **Nomes comuns:** a conferência de pareceres e a de versão, da base e do head, deram a mesma saída e o mesmo código sobre a `develop` e a `homolog` reais (só leitura, sem release: a parte do changelog fica com os testes).
- **Mensagens:** as recusas de parecer dizem o arquivo e o motivo. A correção sugerida para o fragmento serve para `.md` e não para `.MD` (A1). Não segura o PR: a recusa é segura, o caso é raro (`forge-changelog novo` grava sempre `.md`) e o pedido do item não o cita.
- **Tamanho e testes:** 25 linhas novas de código, um comportamento; 12 mutantes declarados, com a mutação do diff verde no CI.

afrouxamento real: não. A lista só cresce (nomes antes fora da conta e `.MD`), o item ilegível passa a parar, e o erro do git na lista de fragmentos, antes tolerado, também para.

Rodado aqui: `python3 -m unittest -q tests.test_promover_nome_com_acento`, 7 testes, OK. A suíte e a mutação são as do CI.

- ci: 113d408da4bf213ba2c74af4ee2f36a49eda1bf0 verde
