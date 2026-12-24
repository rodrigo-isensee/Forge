---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-clone-fora-da-pasta-vigiada
commit: afca06cca0ca230872ee384294476fa7b7ca4313
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1705, teste da sessão vigiada com HOME próprio, E1.3551)

- ci: afca06cca0ca230872ee384294476fa7b7ca4313 verde

## Gatilhos
Gatilhos: controle do Forge (só o teste de `hooks/_comum.py`; nenhum arquivo de `hooks/` muda).

## Conclusão
Aprovado, sem achado. Li o diff inteiro contra a `develop` (o teste e o fragmento) e o código que o teste exercita: `hooks/_comum.py:261-287`.

**Trocar o HOME no teste pode esconder um caso em que a sessão vigiada deixa de ser vigiada?** Não.
- O único assert cujo resultado dependia do HOME é o `assertFalse` (`tests/test_hooks.py:1803`), que confere o caso não vigiado. Ele nunca pegaria a perda de vigilância: se ela ocorresse, ele passaria, antes e depois da mudança.
- Os dois `assertTrue` (`tests/test_hooks.py:1804` e `:1807`) usam `clone_do_forge=True` e se decidem em `hooks/_comum.py:279`, antes de a pasta vigiada ser consultada. Continuam cobrando a vigilância no clone.
- O teste fica mais firme nesse ponto: com o HOME real e a pasta temporária dentro da pasta vigiada, os `assertTrue` poderiam passar só pelo lugar da pasta (`hooks/_comum.py:285`), mesmo com a regra do clone quebrada. Com o HOME próprio, não.
- O `assertFalse` também exclui a decisão por erro: exceção em `sessao_vigiada` devolve verdadeiro (`hooks/_comum.py:286`) e derrubaria o teste.
- A troca vale só dentro do bloco `with`, e o `mock.patch.dict` restaura o ambiente na saída. Não alcança outro teste nem o hook em uso.

**Há afrouxamento real?** Não. Nenhum assert saiu ou mudou, e não há `skip`, repetição, limiar nem regra alterada. O código dos hooks é o mesmo da base.

## Limite desta revisão
Este teste não confere o caso positivo da pasta vigiada (sem raiz declarada, pasta corrente dentro dela), nem antes nem depois do PR. Numa busca por texto nos testes de hook não vi assert direto dele; não o provei por mutação. É anterior ao PR e não pesa no veredito.

## Provas executadas
- O teste alterado passa na minha cópia, no ambiente normal e com a pasta temporária dentro de uma pasta vigiada forjada, que é a situação que o derrubava.
- A queda do teste antigo e a do novo com a worktree posta na pasta vigiada são prova do autor, no corpo do PR; não as repeti.
- CI deste commit (run 51523405854): concluído com sucesso, com a suíte verde nas 10 partes. Só a `bateria` espera o parecer.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca dependência, workflow nem credencial. O `gitleaks` não está no ambiente desta revisão; li o diff e não vi segredo.
