---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-oraculo-diz-remedio
commit: af52980ca8bebca71711370fadc46f0fb59178cb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, a falta por teste de oráculo diz o remédio (PR 1809)

## Parecer
Aprovado, sem achados. O diff faz só o que o item pede: em `bin/forge-abrir-pr`, a falta de `tests/test_oraculo_*.py` ganha a frase do remédio.

- ci: af52980ca8bebca71711370fadc46f0fb59178cb verde

## Perguntas do brief
- **Só o texto mudou?** Sim. A condição que decide a falta é a mesma da develop; a função nova só devolve o sufixo da mensagem. Comparei `fora_do_brief` da develop com a deste head, com 11 nomes, três linhas `arquivos:` (sem o oráculo, com ele, com a pasta `tests/`), com e sem a raiz do repositório: as mesmas faltas, na mesma ordem, e iguais quando se tira o sufixo.
- **A frase bate com a regra do `entrega` e do `forge-check`?** Sim. O `realinhado_do_declarado` não aceita o oráculo como teste do head, e o `isencao_do_dono` não o isenta como patch do dono (os dois por `NUNCA_PATCH_DO_DONO`). Resta a declaração na linha `arquivos:`, por caminho, pasta ou glob, como a frase diz. "Do portão" bate com a regra do `hooks/conformidade.json` para o mesmo caminho.
- **Afrouxamento real: não.** Nada que era recusado na develop passa a ser aceito.

## Conferência
- O sufixo sai só nos nomes que a regra trata como oráculo: `test_oraculos.py`, o `.txt`, o de subpasta e o de pasta com o mesmo prefixo mantêm o texto de antes.
- Testes: as classes `ForaDoBriefDireto`, `ArquivosDoBrief` e `RealinhadoComoNoEntrega` de `tests/test_forge_abrir_pr.py`, 19 verdes nesta cópia. Os dois testes mudados exigem a frase inteira, sem afrouxar a asserção.
- Mutantes: os três de `tests/mutantes/v052-abrir-pr-oraculo-diz-remedio.json` cobrem a frase presente, a frase só no oráculo e a recusa sem declaração; o check de mutação das specs do diff está verde no head.
- Nenhum leitor da mensagem antiga em `bin/`, `hooks/` ou `scripts/` depende do fim da linha.
- Tamanho: um comportamento, dentro do teto por item. Fragmento em `changelog.d/` presente; critério de reversão no PR.
