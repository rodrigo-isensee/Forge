---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-suite-prazo-sem-proc
commit: 868c024ebd29d851998c51ccc91785776687222f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, E900.414 (PR 1804)

Aprovado, sem achados. Quando a leitura dos descendentes falha no estouro do prazo, a parte encerra os grupos dos filhos, avisa o que não leu, publica a anotação e sai vermelha. Com a leitura sã, o caminho é o mesmo da develop.

- ci: 868c024ebd29d851998c51ccc91785776687222f verde

Check-runs do commit: todos concluídos, nenhum fora de sucesso ou pulado. Inclui as 10 partes da suíte, `mutação (specs do diff)`, `bateria (verificações longas)`, instalação e catraca.

## Respostas às perguntas
1. **O tratamento da falha de leitura é o mínimo, sem engolir outro erro?** Sim. O `try` cobre só a chamada de `descendentes()` e captura só `OSError` (`scripts/suite-partes.py:135-138`). Numa sonda sobre `matar_tudo` com um filho de brinquedo, `PermissionError` e `FileNotFoundError` foram tratados, com aviso e filho encerrado; `ValueError` e `RuntimeError` subiram. A falha tratada não some: a linha de aviso leva o nome da classe do erro, e sai depois do encerramento, então um descritor quebrado não o impede.
2. **Desligar o `vigiar_pai` no filho de brinquedo é a prova certa ou esconde um caminho real?** É a prova certa. O vigia (`scripts/suite-paralela.py:310`) encerra o grupo do filho cerca de 1 s depois da saída do pai. Com ele ligado, a trava do teste se soltava mesmo sem o encerramento do estouro, e o mutante dessa guarda sobrevivia (relato do PR sobre o head anterior, que não refiz). Desligado, só o `killpg` de `matar_tudo` a solta, e a mutação do commit revisado ficou verde. A troca fica no módulo de brinquedo: o vigia de produção não mudou e segue como segunda proteção. O que o teste deixa de exercitar é essa redundância, que não é o objeto dele.
3. **Há afrouxamento real?** **afrouxamento real: não.** Em relação à develop, o encerramento cobre um caso a mais. Prazo, guarda de completude e código de saída não mudaram; nenhuma asserção saiu, e o teste do caso são ganhou uma (o aviso não aparece).

## Checklist
- Escopo: 6 linhas a mais e 1 a menos em `scripts/suite-partes.py`, um comportamento só, dentro do teto por item.
- Clareza: o comentário de cada ramo diz o motivo; nenhuma função nova, nenhuma duplicação.
- Testes: um por momento do estouro (execução e descoberta), mais a asserção no caso são. Vermelho na base conferido no parecer do QA.
- Mutantes declarados: cobrem o tratamento da falha, o encerramento dos grupos sob falha e os dois sentidos da condição do aviso.
- Fragmento em `changelog.d/`, critério de reversão e medida estão no PR.
- Segurança: parecer do `security-engineer` em `docs/security/v052-suite-prazo-sem-proc.md`.

## Provas
- `tests.test_suite_partes.PrazoDaParte`: 15 testes, `OK`, 84,3 s, na cópia de revisão. O head da cópia só soma os pareceres de QA e segurança ao código revisado.
- A sonda do item 1, com a falha injetada na leitura.

Não verificado: um `/proc` de fato ilegível; as falhas foram injetadas. Suíte inteira e mutação, só pelo CI.
