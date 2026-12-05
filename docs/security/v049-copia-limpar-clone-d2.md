---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-clone-d2
commit: 7338650994fa4cd3262521202d9de0917ee3d241
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.380, PR 1210)

Gatilhos: apagamento de cópia de trabalho (perda de segredo ou trabalho não enviado), controle do Forge (`bin/forge-copia limpar`).

- ci: 7338650994fa4cd3262521202d9de0917ee3d241 verde
- detalhe: `gh pr checks 1210` com rc=0 no head 73386509 (run 47490908455, suíte 10/10, bateria, catraca e instalação verdes); só `bateria (espera parecer)` pendente, à espera deste parecer.

## Escopo lido
Diff `2191ba45..73386509`: `bin/forge-copia:38-39` (docstring COPIA-LIMPAR-PYCACHE), `bin/forge-copia:298-306` (`gerado`), `bin/forge-copia:313` e `:320-321` (status com `-z -uall` e o filtro), `tests/test_forge_copia.py:729-755`. Relidos sem mudança: `ler` (`bin/forge-copia:251-257`, não corta a saída), o laço de `sujeira` (`:318-327`) e as duas chamadas antes e logo antes do `shutil.rmtree` (`:371`, `:377`, `:385`).

## Conclusão
O limpar só deixa de contar a entrada `!! <...>/__pycache__/<nome>.pyc` (ignorada, com `__pycache__` como pasta-mãe imediata e sufixo `.pyc`). Qualquer outra entrada do status (mudança, não rastreado, renomeação, ignorado de outro tipo, inclusive dentro do `__pycache__` ou em subpasta dele), stash, commit fora da origem e worktree ligada continuam segurando a cópia. Afrouxa: não (nenhuma regra com ID nem invariante de `tests/config.json` muda; o recorte é o bytecode refeito sozinho, que a stack nem importa sem a fonte).

Por que o filtro não é contornável:
- Com `-z` o caminho sai literal, sem aspas, e o separador é NUL, que nenhum nome contém: espaço e quebra de linha não forjam uma entrada `!! `. Um nome que "forja" `!! x/__pycache__/y.pyc` precisa ter de fato uma pasta `__pycache__` e o sufixo `.pyc`, e ser ignorado: é o próprio bytecode.
- Renomeação (`R  novo\0antigo`): o campo `antigo` fica solto no split, mas a entrada `R  novo` segue e a cópia fica.
- Symlink: `__pycache__` como symlink para fora aparece como `!! bin/__pycache__` (arquivo para o git) e segura; um symlink `l.pyc` dentro do `__pycache__` sai, e o `shutil.rmtree` apaga o link sem seguir o alvo.
- Repositório aninhado ignorado sai como `!! sub/` e segura; `.env` ignorado segura.
- O `-uall` só expande a lista (antes o `--ignored` dava a pasta inteira); a saída maior fica na memória do processo, sem efeito de segurança.

Teste: `tests/test_forge_copia.py:735` (pycache gerado sai, clone `--d2` e com branch) e `:744` (notas no pycache, pyc fora do pycache, pyc na raiz e pycache não ignorado ficam); rodei os dois e a classe `Limpar` (41 testes, OK) na cópia de revisão.

Sondas locais (não provam bloqueante, por isso fora do bloco `## Sondas`): o status real do git com o filtro `gerado` importado do `bin/forge-copia` em repositórios descartáveis, 14 casos: espaço, quebra de linha no nome da pasta, `.env` ignorado, `segredo.pyc.bak` no pycache, pyc em subpasta do pycache, `__pycache__` symlink para fora, `l.pyc` symlink para pasta fora (alvo intacto após o `rmtree`), repositório aninhado ignorado, não rastreado com pyc, pasta vazia, tudo ignorado, renomeação indexada e arquivo `.pyc` sem nome. Todos com o resultado esperado (só o bytecode ignorado e o vazio saem).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, git e a biblioteca padrão da stack; nenhuma varredura externa (o diff não traz dependência, workflow nem segredo).
