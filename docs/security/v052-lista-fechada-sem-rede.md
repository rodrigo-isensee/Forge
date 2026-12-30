---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-lista-fechada-sem-rede
commit: f3b8d10b7b3830acd5bf007c4abb6c25c3669ad4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1143 (PR 2005, revalidação)

Aprovado, sem achados. Em produção mudou só o texto da recusa. Ele não mostra endereço, senha nem erro do git, e as saídas que indica não enfraquecem a leitura.

Gatilhos: controles do Forge (leitura que decide se o parecer em arquivo vale; `bin/forge_pareceres.py`).

- ci: f3b8d10b7b3830acd5bf007c4abb6c25c3669ad4 verde

## Achados

## Sondas

## Delta lido
De d2350b975199a1312290c6982973e8fbddd3d847 ao commit revisado, pelo `forge-check parecer delta`. No domínio, só `bin/forge_pareceres.py:601-607`. Fora dele, lidos também: o fragmento do changelog, três testes novos e dois mutantes novos. O parecer anterior não tinha achados.

1. **Só o texto mudou em produção?** Sim. A estrutura do código, comparada sem os textos, é igual nas duas versões, e um único texto difere: o da recusa. A condição que recusa (`bin/forge_pareceres.py:600`) é a mesma.
2. **O texto mostra endereço, senha ou erro do git?** Não. É fixo, sem valor interpolado; `<endereço>` é literal.
3. **A saída indicada enfraquece a leitura?** Não.
   - Gravar no `origin` o endereço completo mantém a leitura no servidor que a cópia declara. O desvio da config global segue ignorado.
   - A credencial da config global já era repassada à leitura (`bin/forge_pareceres.py:415-436`), e o texto não manda pô-la no endereço.
   - A chave ou o host no `~/.ssh/config` é config do usuário, fora da cópia; o programa de `core.sshCommand` e as variáveis `GIT_*` seguem sem efeito.
   - Repetir no terminal do usuário não libera nada na sessão do agente. O texto não sugere desligar o sandbox nem pular a conferência.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma condição, opção do git ou variável mudou; muda só o que a recusa explica. Nenhum teste saiu, e os novos fixam que o programa de ssh do usuário não roda na leitura.

## Provas
- Sondas em repositórios descartáveis, com senha de mentira no endereço em https, http e ssh, com e sem proxy na config da cópia: seis recusas com o texto fixo, sem senha nem endereço no texto ou no aviso.
- Desvio na config global para outro repositório: o git do terminal leu o desvio; a leitura seguiu no `origin` declarado.
- `tests/test_lista_fechada_sem_rede.py`: 10 testes, `OK`, na cópia de revisão.
- Suíte e mutação das duas specs do diff: verdes no CI do commit revisado. Fora do verde, só `bateria (pareceres)`, `bateria` e `catraca`, que esperam o parecer ou o rótulo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, a comparação e as sondas acima e o teste novo. Suíte e mutação só no CI.
