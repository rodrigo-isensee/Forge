---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-apoio-copia-forge-check
commit: 3cfd35f9b0c8b012f40811e29ebe94e84aee1adf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.969 (PR 1988)

Aprovado, com uma recomendação não explorável. Só mudam `tests/` e o fragmento do changelog. A troca da cópia não enfraqueceu nenhum teste de trava ou de recusa.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer é pedido pela classe C (testes de controle do envio).

- ci: 3cfd35f9b0c8b012f40811e29ebe94e84aee1adf verde

afrouxamento real: não. Nenhuma asserção, valor esperado ou caso saiu ou mudou; as linhas retiradas são só de cópia e de importação. O PR ainda acrescenta uma guarda, que reprova a cópia avulsa nova.

## Achados
- A1 (recomendado) tests/apoio_copia_forge_check.py:16 · não explorável: se o destino já tiver um link com o nome do script, a cópia grava no alvo dele, fora da pasta (reproduzido). A cópia anterior com `shutil.copy` fazia o mesmo, e nenhum chamador planta link ali: todos usam pasta temporária própria.

## Sondas

## Detalhe dos achados
**A1, informativa.** Evidência: numa pasta descartável com `forge-check` como link para um arquivo de fora, `copiar_forge_check` sobrescreveu esse arquivo. Caminho de ataque: não há; quem pudesse plantar o link já teria a conta de quem roda os testes. Correção opcional: recusar o destino que é link. Esforço P. Dono: o autor do PR.

## O que foi conferido
- **Testes de recusa:** li todas as trocas. Os que esperam bloqueio ou aviso de versão (`tests/test_forge.py`), política ilegível (`tests/test_brief_forma_aceita.py`), recusa do commit (`tests/test_decisor.py`) e script do CI ausente (`tests/test_medidas_m14b.py`) seguem com a mesma asserção sobre código de saída ou mensagem.
- **Módulo a mais na cópia:** hoje só `bin/forge_check_brief_cache.py` passa a ir junto. Os demais módulos de `bin/` não vão, e os testes que exigem a falta de um deles seguem com a cópia só do script, listados pelo nome em `EXIGEM_A_FALTA`.
- **Cópia do cache sem git:** `tests/test_forge.py` chama o apoio e depois grava o script com o conteúdo do caso; o conteúdo conferido pelo teste não mudou.
- **Onde escreve:** o destino é sempre a pasta recebida mais o nome do arquivo de origem, sem caminho vindo de entrada. Ressalva do link em A1.
- **Limite da guarda nova:** ela não vê a cópia cujo nome chega por variável ou parâmetro. Está declarado no código e no PR, e não protege controle: serve à manutenção dos testes.

## CI e testes
No commit revisado, as 10 partes da suíte, o teto de pulados, a instalação, a catraca e a mutação das duas specs do PR estão verdes; só a espera do parecer está pendente. Aqui rodei só `tests/test_apoio_copia_forge_check.py`: 5 testes, todos passam.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, uma sonda local em pasta descartável e o teste novo. Suíte e mutação só no CI.
